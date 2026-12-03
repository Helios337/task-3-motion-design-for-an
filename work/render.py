#!/usr/bin/env python3
"""Render motion graphics over the supplied avatar video."""

from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source.mp4"
TIMELINE = ROOT / "timeline.json"
OUTPUTS = ROOT.parent / "outputs"
SOURCE_DURATION = 76.096
FPS = 25
OVERLAY_FPS = 1
FONT_PATH = "/System/Library/Fonts/SFNS.ttf"
PAPER = (245, 247, 242, 255)
INK = (11, 13, 16, 228)
LIME = (215, 255, 79, 255)
SLATE = (156, 163, 175, 255)


def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_PATH, size)


def fit_lines(draw: ImageDraw.ImageDraw, text: str, max_width: int, typeface) -> list[str]:
    lines = []
    for paragraph in text.split("\n"):
        current = ""
        for word in paragraph.split():
            candidate = f"{current} {word}".strip()
            if draw.textbbox((0, 0), candidate, font=typeface)[2] <= max_width:
                current = candidate
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
    return lines


def validate_timeline(timeline: dict) -> None:
    previous_end = 0.0
    for segment in timeline["segments"]:
        if not (segment["start"] < segment["end"] <= SOURCE_DURATION):
            raise ValueError(f"Invalid segment bounds: {segment}")
        if segment["start"] < previous_end:
            raise ValueError(f"Overlapping segments: {segment}")
        if not segment["caption"].strip() or not segment["card"].strip():
            raise ValueError(f"Empty visual content: {segment}")
        previous_end = segment["end"]


def draw_text(draw, xy, text, size, max_width, fill=PAPER, spacing=8):
    typeface = font(size)
    x, y = xy
    for index, line in enumerate(fit_lines(draw, text, max_width, typeface)):
        draw.text((x + 2, y + index * (size + spacing) + 2), line, font=typeface, fill=(0, 0, 0, 220))
        draw.text((x, y + index * (size + spacing)), line, font=typeface, fill=fill)


def draw_card(draw, x, y, label, portrait):
    width, height = 360, 88 if portrait else 76
    draw.rounded_rectangle((x, y, x + width, y + height), radius=14, fill=INK)
    draw.rectangle((x, y, x + 7, y + height), fill=LIME)
    typeface = font(28 if portrait else 23)
    draw.text((x + 26, y + (height - typeface.size) // 2 - 2), label, font=typeface, fill=PAPER)


def make_overlay_frame(width: int, height: int, portrait: bool, timestamp: float, timeline: dict) -> bytes:
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    if timestamp < 5.2:
        draw.text((72, 90 if portrait else 72), "MARKET SIGNAL  /  01", font=font(24), fill=LIME)
        draw_text(draw, (72, 140 if portrait else 122), timeline["title"], 54 if portrait else 66, 900 if portrait else 520, PAPER, 4)
        draw.text((74, 260 if portrait else 220), timeline["subtitle"], font=font(26), fill=SLATE)
    active = next((segment for segment in timeline["segments"] if segment["start"] <= timestamp <= segment["end"]), None)
    if active:
        index = timeline["segments"].index(active)
        card_x = 72 if portrait else (82 if index % 2 == 0 else 1480)
        card_y = 150 if portrait else 260
        draw_card(draw, card_x, card_y, active["card"], portrait)
        if active.get("metric"):
            draw_text(draw, (card_x, card_y + 106), active["metric"], 84 if portrait else 90, 430, LIME, 0)
        caption_y = 1500 if portrait else 900
        caption_width, caption_size = (930, 42) if portrait else (1500, 38)
        lines = fit_lines(draw, active["caption"], caption_width, font(caption_size))
        box_h = len(lines) * (caption_size + 8) + 44
        box_x = 45 if portrait else 150
        box_w = width - 90 if portrait else width - 300
        draw.rounded_rectangle((box_x, caption_y - 20, box_x + box_w, caption_y + box_h), radius=18, fill=INK)
        draw.rectangle((box_x, caption_y - 20, box_x + 7, caption_y + box_h), fill=LIME)
        for line_index, line in enumerate(lines):
            draw.text((box_x + 28, caption_y + line_index * (caption_size + 8)), line, font=font(caption_size), fill=PAPER)
    progress_y = height - (90 if portrait else 38)
    draw.rectangle((60, progress_y, width - 60, progress_y + 5), fill=(245, 247, 242, 70))
    draw.rectangle((60, progress_y, int(60 + (width - 120) * min(1, timestamp / SOURCE_DURATION)), progress_y + 5), fill=LIME)
    return canvas.tobytes()


def render(portrait: bool, timeline: dict) -> Path:
    width, height = (1080, 1920) if portrait else (1920, 1080)
    fg_size, fg_x, fg_y = ((1080, 0, 300) if portrait else (1000, 460, 40))
    stem = "9x16" if portrait else "16x9"
    base = ROOT / f"base-{stem}.mp4"
    overlay = ROOT / f"overlay-{stem}.mov"
    output = OUTPUTS / f"avatar-explainer-{stem}.mp4"
    base_filter = (
        f"[0:v]split=2[src][blur];[blur]scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},boxblur=18:2,eq=saturation=0.72:brightness=-0.11[bg];"
        f"[src]scale={fg_size}:{fg_size}[fg];[bg][fg]overlay={fg_x}:{fg_y},drawbox=x={fg_x}:y={fg_y}:w={fg_size}:h={fg_size}:color=0xD7FF4F@0.8:t=3[v]"
    )
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(SOURCE), "-filter_complex", base_filter, "-map", "[v]", "-map", "0:a:0", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(SOURCE_DURATION), str(base)], check=True)
    overlay_writer = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{width}x{height}", "-r", str(OVERLAY_FPS), "-i", "-", "-frames:v", str(math.ceil(SOURCE_DURATION * OVERLAY_FPS)), "-c:v", "png", "-pix_fmt", "rgba", str(overlay)], stdin=subprocess.PIPE)
    assert overlay_writer.stdin is not None
    for index in range(math.ceil(SOURCE_DURATION * OVERLAY_FPS)):
        overlay_writer.stdin.write(make_overlay_frame(width, height, portrait, index / OVERLAY_FPS, timeline))
    overlay_writer.stdin.close()
    overlay_writer.wait()
    if overlay_writer.returncode != 0:
        raise subprocess.CalledProcessError(overlay_writer.returncode, overlay_writer.args)
    final_filter = "[1:v]fps=25[ov];[0:v][ov]overlay=0:0:format=auto:shortest=1[v]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(base), "-i", str(overlay), "-filter_complex", final_filter, "-map", "[v]", "-map", "0:a:0", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(SOURCE_DURATION), "-movflags", "+faststart", str(output)], check=True)
    return output


def main() -> None:
    OUTPUTS.mkdir(exist_ok=True)
    timeline = json.loads(TIMELINE.read_text())
    validate_timeline(timeline)
    for portrait in (False, True):
        print(f"Rendering {'9:16' if portrait else '16:9'}…", flush=True)
        print(render(portrait, timeline), flush=True)


if __name__ == "__main__":
    main()

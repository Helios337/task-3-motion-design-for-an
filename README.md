# India's Banking Comeback

An avatar explainer turned into a finished short-form video.
The original square talking-head clip gets a blurred cinematic backdrop, kinetic captions, keyword cards and a progress bar, exported in both 16:9 and 9:16.

![Frame from the 16:9 render](work/verify/avatar-explainer-16x9-18.jpg)

## What was built

| Output | Resolution | Codec | Duration | Size |
|---|---|---|---|---|
| `outputs/avatar-explainer-16x9.mp4` | 1920x1080 | H.264 / AAC | 76.10s | 10.3 MB |
| `outputs/avatar-explainer-9x16.mp4` | 1080x1920 | H.264 / AAC | 76.10s | 10.8 MB |

Both files keep the source audio and runtime untouched.
Each render contains:

- A graded, blurred copy of the avatar as fill so the square source fits wide and vertical frames without black bars.
- A sharp 300 px inset of the avatar with a thin lime border.
- A title block for the first 5.2 seconds, then per-segment cards such as `THE COMEBACK`, `2.8% 10-YEAR LOW`, `15% GROWTH`, `PROFITS ↑ RISK ↓` and `THE DEPOSIT WAR`.
- Timed caption boxes in a safe area, plus large lime metrics on the key statistics.
- A lime progress bar along the bottom edge.

The content is India's banking story: the NPL cleanup, credit growth, record bank profits, and the deposit war that follows.

## How it works

The pipeline is two passes of ffmpeg driven by one Python file.

1. `render()` builds a base video: source scaled and cropped into a blurred, desaturated background, with the square avatar overlaid and framed.
2. `make_overlay_frame()` draws one RGBA frame per second with Pillow: title, active card, metric, caption box and progress bar.
3. ffmpeg encodes those frames into a transparent PNG overlay, then composites it over the base and passes the original audio through.

Content lives in `work/timeline.json`; rendering logic lives in `work/render.py`.
To change the video, edit the timeline and rerun the script. No code changes needed.

## Requirements

- `ffmpeg` and `ffprobe` on `PATH`
- Python 3.10+
- Pillow (`pip install pillow`)
- macOS, because the font path is hardcoded to `/System/Library/Fonts/SFNS.ttf` (see Known limits)

## Usage

```bash
# Render both aspect ratios into outputs/
python3 work/render.py

# Validate the timeline before rendering
python3 -m unittest work/test_timeline.py

# Check the encoded files
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height -of compact outputs/avatar-explainer-16x9.mp4
```

`render.py` reads `work/source.mp4` and writes `work/base-*.mp4`, `work/overlay-*.mov` and the final files in `outputs/`.
A full render takes a few minutes because the overlay is regenerated at 1 fps.

## Timeline format

```json
{
  "title": "India's banking comeback",
  "subtitle": "The cleanup is done. The deposit war is next.",
  "segments": [
    {
      "start": 10.00,
      "end": 16.16,
      "caption": "NPLs are at a 10-year low, around 2.8%.",
      "card": "2.8%  •  10-YEAR LOW",
      "metric": "2.8%"
    }
  ]
}
```

- `start` / `end` are seconds and must not overlap.
- `caption` is the bottom caption box; `\n` starts a new line.
- `card` is the label on the dark keyword card.
- `metric` is optional and renders as a large lime number.
- Segments with a gap between them intentionally drop the card for a beat.

## Verification

- `work/test_timeline.py` checks segment ordering, non-empty text and coverage to the end of the source.
- `validate_timeline()` rejects overlapping or out-of-range segments at render time.
- `ffprobe` confirms both outputs are 1080p H.264 with AAC audio at the same 76.096s duration as the source.
- Representative frames in `work/verify/` were pulled from the opening, middle and end of both exports.

## Repo layout

```
SPEC.md                     Brief, visual system, success criteria
tasks/                      Plan and checklist
work/render.py              Compositor and overlay drawing
work/timeline.json          All copy and timing
work/test_timeline.py       Timeline contract tests
work/source.mp4             Original 1080x1080 avatar clip
work/base-*.mp4             Blurred background pass
work/overlay-*.mov          Transparent PNG overlay
work/verify/                Review frames
outputs/                    Final 16:9 and 9:16 videos
```

## Known limits

- The overlay is rasterized at 1 fps and then resampled to 25 fps, so card and caption changes step rather than animate. Raise `OVERLAY_FPS` for smoother motion at the cost of render time.
- The font path is macOS-only. On other systems, change `FONT_PATH` to a local sans-serif file.
- `SOURCE_DURATION` is hardcoded to 76.096. Re-probe the source if you swap the clip.
- `work/models/` (Whisper weights) and `.venv/` are gitignored and not part of the deliverable.

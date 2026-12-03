# Spec: Avatar Explainer Motion Design

## Objective
Turn the supplied avatar voiceover video into a watchable explainer by layering synced kinetic typography, captions, iconographic beats, and restrained transitions over the original video and audio. The source voiceover and duration remain unchanged.

## Inputs and outputs
- Input: `work/source.mp4`, downloaded from the URL in the brief.
- Primary output: `outputs/avatar-explainer-16x9.mp4`, 1920x1080, H.264/AAC.
- Bonus output: `outputs/avatar-explainer-9x16.mp4`, 1080x1920, H.264/AAC.
- Reusable workflow: `work/render.py` and `work/timeline.json`.

## Commands
- Inspect: `ffprobe -v error -show_format -show_streams work/source.mp4`
- Render both: `python3 work/render.py`
- Verify media: `ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of json outputs/avatar-explainer-16x9.mp4 outputs/avatar-explainer-9x16.mp4`

## Visual system
- Typeface: system sans with bold display weight; no external font dependency.
- Palette: near-black #0B0D10, warm white #F5F7F2, electric lime #D7FF4F, cyan #67E8F9, muted slate #9CA3AF.
- Hierarchy: small eyebrow → large keyword/title → supporting caption → progress marker.
- Motion: ease-out entrances, 2–4 px rule reveals, subtle scale/position drift; no distracting full-frame effects.

## Testing strategy
- Unit-like timeline validation: every graphic interval has `start < end`, text is non-empty, and intervals are within source duration after probing.
- Render verification: output exists, video is 1080p, H.264, has AAC audio, and matches source duration within 0.15 seconds.
- Manual visual check: inspect representative frames from opening, midpoint, and end in both aspect ratios.

## Boundaries
- Always: preserve source audio and runtime; keep captions readable; use only local/generated assets.
- Ask first: replacing the avatar, changing the script, adding licensed music, or publishing externally.
- Never: commit secrets, download unlicensed music, or silently trim the supplied video.

## Success criteria
- Motion graphics are visibly timed to the voiceover structure rather than random decoration.
- Captions are legible and placed in a safe area.
- Both exports are 1080p, correctly encoded, and the same duration as the source.
- The workflow can be reused by editing one timeline file.

## Open questions
- Exact spoken script is not supplied separately; timing is inferred from the audio waveform and inspected frames, with captions kept concise and evergreen.

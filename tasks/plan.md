# Implementation Plan: Avatar Explainer Motion Design

## Overview
Build a self-contained ffmpeg/Python compositor that scales the square avatar video into two social-safe layouts and overlays a reusable timeline of captions, keyword cards, and simple vector accents.

## Architecture decisions
- Use ffmpeg filter graphs plus generated SVG/PNG overlays instead of a heavyweight runtime; this keeps the deliverable portable and fast to rerender.
- Keep content/timing in `work/timeline.json`; keep rendering logic in `work/render.py`.
- Use the source audio unchanged with `-map 0:a -c:a copy` where compatible, otherwise AAC at a transparent bitrate.

## Task list
1. Acquire and inspect source media; record duration and dimensions.
2. Create timeline schema, captions, and graphic beat definitions.
3. Implement reusable compositor for 16:9 and 9:16.
4. Render and verify encoded outputs.
5. Review representative frames and refine spacing/contrast.

## Risks and mitigations
| Risk | Impact | Mitigation |
|---|---|---|
| Script is not supplied | Medium | Use concise visual keywords and timed caption cards derived from the voiceover pacing; preserve audio.
| Source is square | Medium | Use blurred/graded side fill and foreground crop so avatar remains prominent in both layouts.
| System font variation | Low | Prefer common macOS sans fallback and render text through Pillow with measured bounds.

## Verification checkpoints
- After timeline: JSON validation passes.
- After compositor: a short test render succeeds and ffprobe reports expected dimensions.
- Complete: full renders, duration match, representative-frame review.

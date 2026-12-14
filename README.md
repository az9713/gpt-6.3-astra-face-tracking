# Thirty seconds of facial movement

https://github.com/user-attachments/assets/4914ddde-15a0-441a-9fef-01b216000cfe

[**Watch on GitHub Pages**](https://az9713.github.io/gpt-6.3-astra-face-tracking/) · [Explore frame by frame](https://az9713.github.io/gpt-6.3-astra-face-tracking/DEVELOPMENT-JOURNEY.html#player) · [Download the MP4](https://raw.githubusercontent.com/az9713/gpt-6.3-astra-face-tracking/main/output/tracked.mp4)

Which 30 seconds in a 33-minute video show the most facial change? This experiment measures five visible movements in a presenter’s camera inset, compares **8,431 eligible intervals**, and renders the selected 900 frames with a synchronized facial mesh and timeline.

**Try it at 10.600 seconds.** Watch the smile, the brows drawing together at 12.500, then one eye narrowing at 13.500. The mesh preserves left and right. The blue trace averages them. The values describe visible movement on a clip-relative scale. They cannot tell us what the presenter felt.

## Phase 2 · What changes when we hear the words?

[**Play the multimodal analysis**](https://az9713.github.io/gpt-6.3-astra-face-tracking/DEVELOPMENT-JOURNEY.html#multimodal) · [Read the method](MULTIMODAL.md) · [Get the second MP4](https://az9713.github.io/gpt-6.3-astra-face-tracking/output/multimodal.mp4)

At **27.70 seconds**, raised brows and a pitch jump suggest surprise. Listen to the pause and the sentence restart. Emphasis becomes another plausible reading. The new tab lets you compare the face alone, then add voice, then reviewed speech context across **17 passages**. The combined reading differs from the first in 11 passages. Five remain unclear.

The pitch, recording level and word timing come from the audio. The passage descriptions and interpretation rules were written for this clip. The [measurements and labels](multimodal/analysis.json) describe possible readings of the delivery. They cannot establish the speaker’s emotional state.

## Explore the experiment

[![Five traces from the selected interval. Open the interactive weighting experiment.](journey/traces.svg)](https://az9713.github.io/gpt-6.3-astra-face-tracking/DEVELOPMENT-JOURNEY.html#lab)

- [Read the eight-section account](DEVELOPMENT-JOURNEY.md) for the original request, architecture, scoring equations, worked frame, failures and verification.
- [Download the repository](https://github.com/az9713/gpt-6.3-astra-face-tracking/archive/refs/heads/main.zip), extract it and open **DEVELOPMENT-JOURNEY.html**. The local reader plays the MP4, steps through individual frames and lets you change the ranking weights. No installation or server is required.
- To reproduce the analysis from authorized source media, follow [section 8 of the guide](DEVELOPMENT-JOURNEY.md#8-where-things-stand--running-it-yourself). The scripts preserve the original 1080p30 camera layout and fixed frame numbers. Use a scratch checkout because rendering overwrites the example file.

The original selection is **00:21.400–00:51.400**. Increasing the weight on movement range from 55% to 70% switches the winning start to **11:35.400**. Both answers are defensible under different definitions of change.

## How the pieces fit

| Step | Code | Result |
|---|---|---|
| Inspect the layout | [survey.py](survey.py) | Time-labelled sample grids |
| Measure at 5 Hz | [scan.py](scan.py), [measure.py](measure.py) | Face boxes, pose and MediaPipe coefficients |
| Compare 30-second windows | [rank_windows.py](rank_windows.py) | Ranked hypotheses and nonoverlapping candidates |
| Remeasure at 30 fps | [detail.py](detail.py) | Projected landmarks and five cues per frame |
| Draw and encode | [playback.py](playback.py), [export.py](export.py) | Annotated and clean movies, individual pictures, contact sheet |
| Check the result | [verify.py](verify.py), [score audit](journey/audit.py), [media audit](journey/check_media.py) | Timing, ranking, pixel correspondence and audio alignment |
| Combine face, voice and words | [signals](multimodal/signals.py), [rules](multimodal/analyze.py), [render](multimodal/render.py), [checks](multimodal/check.py) | Pitch, audio level, pace and three readings per passage |

Codex coordinated the build. GPT-6.3 Astra wrote the clean export and contact-sheet code and reviewed the candidates. Google’s [MediaPipe Face Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker) performed inference locally. Python, NumPy, OpenCV, Pillow and FFmpeg handled the analysis and render. The five cue definitions, scoring weights and display are specific to this project.

## Credits and scope

The demonstration includes a 30-second camera excerpt and audio from [Bijan Bowen’s game-development test](https://www.youtube.com/watch?v=V8bwQmNM1Y8&t=21s). [Creator Magic’s demonstration around 07:00](https://www.youtube.com/watch?v=SRUtyfs-cD8&t=420s) inspired the visual approach. No affiliation or endorsement is implied. Rights in the source media remain with their respective holders. This repository grants no permission to reuse that material.

The original videos, clean clip, frame collections, model weights, raw measurements and local environment are excluded. See [the original brief](README.txt).

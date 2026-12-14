# GPT-6.3 Astra · Multimodal Emotion Analysis

At **27.70 seconds**, Bijan Bowen raises his brows and his pitch jumps. Does he sound surprised? Replay the preceding pause and listen for the sentence restart. The same movement can read as emphasis.

[![Play the 30-second comparison of Bijan Bowen’s facial movement, voice and speech context](journey/multimodal-preview.png)](https://az9713.github.io/gpt-6.3-astra-multimodal-emotion-analysis/DEVELOPMENT-JOURNEY.html#watch)

[**Play the 30-second comparison**](https://az9713.github.io/gpt-6.3-astra-multimodal-emotion-analysis/DEVELOPMENT-JOURNEY.html#watch) · [Download the annotated MP4](https://az9713.github.io/gpt-6.3-astra-multimodal-emotion-analysis/output/multimodal.mp4) · [Read the development journey](https://az9713.github.io/gpt-6.3-astra-multimodal-emotion-analysis/DEVELOPMENT-JOURNEY.html#multi-method)

## Phase 2 · Face, voice and words

We compare three readings of the same 30 seconds. The player shows each interpretation alongside the evidence that produced it. Select **Pitch jump** to inspect the restart, or **Self-correction** to hear how the wording changes the interpretation of a squint.

| Evidence available | What the analysis uses | Reading at 27.70 s |
|---|---|---|
| Face | Five movement traces summarized over a passage | Surprised |
| Face and voice | Pitch, recording level, voicing and pace | Surprised |
| Face, voice and context | A reviewed description of the speech act and any obstruction | Emphatic |

Across **17 passages**, the final reading differs from the face-only reading in **11**. Five end in **Unclear**, covering 8.53 seconds. These numbers describe how often the rules disagree. The speaker’s feelings are unknown.

The [multimodal guide](MULTIMODAL.md) explains how MediaPipe, Praat and Whisper feed into hand-written rules, which decisions required review and how to [audit the results](MULTIMODAL.md#audit-the-published-results) with Python’s standard library. The [data file](multimodal/analysis.json) includes timing, measurements, paraphrases and three readings per passage. This is a worked example for a single recording.

## Phase 1 · Facial tracking

https://github.com/user-attachments/assets/4914ddde-15a0-441a-9fef-01b216000cfe

[**Watch facial tracking**](https://az9713.github.io/gpt-6.3-astra-multimodal-emotion-analysis/) · [Explore frame by frame](https://az9713.github.io/gpt-6.3-astra-multimodal-emotion-analysis/DEVELOPMENT-JOURNEY.html#player) · [Download the tracking MP4](https://raw.githubusercontent.com/az9713/gpt-6.3-astra-multimodal-emotion-analysis/main/output/tracked.mp4)

Which 30 seconds in a 33-minute video show the most facial change? This experiment measures five visible movements in a presenter’s camera inset, compares **8,431 eligible intervals**, and renders the selected 900 frames with a synchronized facial mesh and timeline.

**Try it at 10.600 seconds.** Watch the smile, the brows drawing together at 12.500, then one eye narrowing at 13.500. The mesh preserves left and right. The blue trace averages them. The values describe visible movement on a clip-relative scale. They cannot tell us what the presenter felt.

## Explore the experiment

[![Five traces from the selected interval. Open the interactive weighting experiment.](journey/traces.svg)](https://az9713.github.io/gpt-6.3-astra-multimodal-emotion-analysis/DEVELOPMENT-JOURNEY.html#lab)

- [Read the eight-section account](DEVELOPMENT-JOURNEY.md) for the original request, architecture, scoring equations, worked frame, failures and verification.
- [Download the repository](https://github.com/az9713/gpt-6.3-astra-multimodal-emotion-analysis/archive/refs/heads/main.zip), extract it and open **DEVELOPMENT-JOURNEY.html**. The local reader plays both MP4s, steps through individual frames and lets you change the ranking weights. No installation or server is required.
- [Rebuild Phase 2 from the public files](MULTIMODAL.md#reproduce-the-published-analysis) using the included word timings, or rerun local speech recognition.
- To reproduce Phase 1 from authorized source media, follow [section 8 of the guide](DEVELOPMENT-JOURNEY.md#8-where-things-stand--running-it-yourself). The scripts preserve the original 1080p30 camera layout and fixed frame numbers. Use a scratch checkout because rendering overwrites the example file.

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

Codex coordinated the build. GPT-6.3 Astra wrote the clean export and contact-sheet code and reviewed the candidates. Google’s [MediaPipe Face Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker) performed inference locally. Python, NumPy, OpenCV, Pillow and FFmpeg handled the analysis and render. For Phase 2, Praat via Parselmouth estimated pitch and faster-whisper supplied word timings. Codex reviewed the speech and wrote the passage annotations, interpretation rules, comparison player and checks. No model was trained on this clip.

## Credits and scope

The demonstration includes a 30-second camera excerpt and audio from [Bijan Bowen’s game-development test](https://www.youtube.com/watch?v=V8bwQmNM1Y8&t=21s). [Creator Magic’s demonstration around 07:00](https://www.youtube.com/watch?v=SRUtyfs-cD8&t=420s) inspired the visual approach. No affiliation or endorsement is implied. Rights in the source media remain with their respective holders. This repository grants no permission to reuse that material.

The original videos, clean clip, frame collections, model weights, transcript, raw landmark coordinates and local environment are excluded. See [the original brief](README.txt).

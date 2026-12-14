# Multimodal Emotion Analysis · Phase 1 from a YouTube URL to a moving mesh

**Date** · 2026-12-13<br>
**Brief** · “Run the prompt in README.txt”<br>
**Deliverable** · [GPT-6.3 Astra · Multimodal Emotion Analysis](https://github.com/az9713/gpt-6.3-astra-multimodal-emotion-analysis)<br>
**Phase 1 render** · [output/tracked.mp4](output/tracked.mp4) · 1280 × 720 · 30 fps · 30.000 seconds · stereo<br>
**Reading options** · [Markdown](DEVELOPMENT-JOURNEY.md) · [Interactive edition for a local checkout](DEVELOPMENT-JOURNEY.html)

**Phase 2** · [Compare face, voice and words](https://az9713.github.io/gpt-6.3-astra-multimodal-emotion-analysis/DEVELOPMENT-JOURNEY.html#multimodal) · [Read the multimodal analysis](MULTIMODAL.md)

Start at **10.600 seconds in the render**. Bijan is smiling. His eyebrows draw together at 12.500. One eye narrows at 13.500. In less than three seconds you can see why a single number for “how much is his face moving?” would have been inadequate. You can also see a flaw in our solution. The mesh shows which eye narrowed. The blue line has already thrown that distinction away.

This is the story of how we made that trade. I wrote it from the build conversation, the scripts, the saved arrays, the rendered files and a fresh audit. I distinguish checks performed during the build from tests added while writing this account. The first build had no Git history. The files can establish what ran. They cannot tell us that every number was the best possible choice.

<!-- PLAYER -->

## 1. The brief — two links with different jobs

The instructions in [README.txt](README.txt) were short enough to reproduce in full.

```text
inspired by creator magic
https://www.youtube.com/watch?v=SRUtyfs-cD8&t=2s
refer to frames around 7:00 in that video



ask Astra 6.3 to extract 30 second of
frames where host's face changes the most in
bijan's video

https://www.youtube.com/watch?v=V8bwQmNM1Y8&t=15s
```

[Creator Magic, around 07:00](https://www.youtube.com/watch?v=SRUtyfs-cD8&t=420s) supplied the visual idea. [Bijan Bowen, GPT-6.3 Astra Is INSANE at Game Development – Full Test!](https://www.youtube.com/watch?v=V8bwQmNM1Y8) supplied the footage. The first link's `t=2s` would have missed the example. I treated both URL time parameters as starting positions for a viewer. The explicit seven-minute instruction governed the reference. The entire Bijan recording was eligible for search.

I interpreted “30 second of frames” as one continuous interval in source order, with the original sound and a separate image for every video frame. A montage of the 900 most unusual frames would have answered a different question. It would also have destroyed the approach, peak and relaxation of each movement.

I interpreted “face changes” as visible changes in facial configuration. Three things can make a face crop change dramatically even if the person keeps the same expression. The camera can move. The head can turn. A hand can pass in front of the eyes. I wanted a method that reduced the influence of all three. The final system handles them unevenly.

The reference showed a face, a moving representation of its geometry, callouts such as “Corner lift”, “Brow height”, “Jaw opening” and “Eyelid gap”, and a timeline. That suggested a useful deliverable beyond the requested extraction. The viewer could see the evidence and the measurement at the same time. I kept the original extraction as a separate local result.

Publication and documentation followed the analysis. The public repository contains the visualization and code. Section 8 outlines the source rights and the files kept out of the repository.

## 2. From two URLs to a reliable frame clock

### 2.1 The empty folder and the wrong Bijan

The Windows project started with only `README.txt`. I checked an earlier catalog of a Bijan video. Its summary pointed to `Vxc5N9hhoVI`, a 44:14 recording. The requested ID was `V8bwQmNM1Y8`. Reusing the earlier notes would have produced plausible commentary about the wrong video. No prior facial tracking pipeline was imported.

The two YouTube watch pages failed to open through the text browsing tool. They remained useful as identifiers. YouTube's oEmbed responses confirmed the channel names and titles. The source title above and Creator Magic's “GPT-6.3 Astra Persistent Mode: I Ran It Overnight” matched the IDs. The video-understanding connector exposed a local-file upload path. I used local decoders and inspected contact sheets instead. This also made every frame number available to the programs that would eventually write the video.

### 2.2 What the URL actually supplied

A URL identifies a presentation. It does not specify which video stream, audio stream, frame rate or crop you will receive. A time in the URL does not establish the first decoded frame of a downloaded file. That is why the first durable input to the Python code is a probed local file.

For this run, I used `python -m yt_dlp` with `--ignore-config`, `--no-playlist`, a 15-second socket timeout and two retries. For Bijan, the format preference was `bv[height<=1080][vcodec^=avc1]+ba[ext=m4a]/bv[height<=1080]+ba/b`. It selected streams 137 and 140. FFmpeg merged them into `work/V8bwQmNM1Y8.mp4`. For Creator Magic, the requested section was `*00:06:20-00:07:50`. The selected formats were `298+140-20`. I saved that reference under `work/SRUtyfs-cD8.mp4`. Those are historical choices. Format availability changes. No cookies, signed media addresses or credentials are part of the repository.

**Permission matters at acquisition as well as publication.** I used an automated downloader in the original session. I did not establish permission for that method or for redistribution. [YouTube’s terms](https://www.youtube.com/static?template=terms) address downloads, automated access and collection of identifying information including faces. For a new experiment, start with your own original export or a file supplied with the appropriate permissions. A public URL alone does not settle those issues. Section 8 separates the public showcase from the reproduction inputs.

I used FFprobe to establish the frame clock. The equivalent inspection command from the project root is

```powershell
ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,start_time,duration,nb_frames,sample_rate,channels -of json work/V8bwQmNM1Y8.mp4
```

| Recorded property | Bijan source | Creator Magic reference excerpt |
|---|---|---|
| Local size | 593,564,533 bytes | 19,516,952 bytes |
| Picture | H.264, 1920 × 1080 | H.264, 1280 × 720 |
| Video clock | 30/1 fps, start 0 | 60/1 fps, start 0 |
| Reported frames | 59,587 | 5,581 |
| FFprobe video duration | 1,986.233333 s | 90.033984 s |
| Audio | AAC, 44,100 Hz stereo, 1,986.281361 s | AAC, 44,100 Hz stereo, 90.018005 s |

The duration mismatch in the reference is instructive. OpenCV reported 5,581 frames. Dividing by 60 gives 93.0167 seconds. FFprobe reports about 90.034 seconds of presented video. The extraction log also showed negative timestamps at startup. Stream copying near a seek boundary can retain material before the requested presentation point. [FFmpeg’s documentation on seeking](https://ffmpeg.org/ffmpeg.html#Main-options) describes that behavior. I did not establish an exact packet-level explanation here. The reference sheet provides approximate labels only.

For Bijan, 59,587 divided by 30 agrees with the video duration. I checked the source against the outputs at the beginning, middle and end. All frame arithmetic below is specific to this source. A variable-frame-rate recording needs presentation timestamps, not just a nominal fps.

### 2.3 Looking before detecting

[Survey.py](survey.py) made a 4 × 6 reference sheet and a 6 × 12 source sheet. For cell `n` out of `N` it sought the sequential frame nearest `(n + 0.35) × frame_count / N`. The offset places the observation inside each interval. It is an arbitrary sampling choice. Sequential `grab()` calls advanced the decoder. Only sampled pictures needed conversion to displayable arrays. I also checked individual frames around five seconds and 10:20 in Bijan's video.

At five seconds there was a driving view from behind the host. At 10:20 a game covered nearly the whole screen. The host appeared in a circular inset at bottom right. The sheet showed that this layout persisted for most of the recording, disappeared for part of the driving segment, and returned. That one observation made a small fixed search area a defensible approximation for this recording.

The control experiment is easy to imagine. If I had subtracted successive full-screen images, a car turning a corner or a menu opening would have received an excellent score. I would have built a game-motion detector.

## 3. Design decisions — what deserves a line on the chart?

### 3.1 Three layers that look like one

The input is a compressed RGB image after decoding and color conversion. Google's pretrained model supplies landmarks and blendshape coefficients. The project code turns a subset of those coefficients into five signals, selects a time interval and draws an original display. These layers have different failure modes. A perfectly rendered eyebrow can still represent a poor estimate.

A **landmark** is a point with a consistent index across detections. A **blendshape score** is an estimated coefficient associated with a facial configuration such as jaw opening. A **cue** in this project is a chosen function of one or more scores. A **display value** is a cue after temporal smoothing and rescaling for this clip.

[MediaPipe Face Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker) supplies 478 three-dimensional landmarks per detected face, 52 blendshape scores when requested, and an optional facial transformation matrix. Opening the downloaded task bundle showed `face_detector.tflite`, `face_landmarks_detector.tflite`, `face_blendshapes.tflite` and `geometry_pipeline_metadata_landmarks.binarypb`. We trained none of them. The face mesh in the movie uses only projected x and y.

### 3.2 How the reference became five measurable cues

The reference called attention to mouth corners, brows, jaw and eyelids. I adopted those four families and added lip rounding to distinguish shapes that jaw opening alone would merge. For example, a speaker can form a narrow, rounded mouth or a wide smile with a similar gap between the teeth. Conversely, eyes may narrow during a smile without the jaw moving. These are visually testable distinctions.

The formulas live in [`cues()`](rank_windows.py). Let `pair(k)` mean the arithmetic mean of the model fields whose names are `kLeft` and `kRight`. The table uses exact field stems. All computations happen before smoothing.

| Chart label | Formula | Search weight | What the number can miss |
|---|---|---:|---|
| Corner lift | `pair(mouthSmile)` | 0.30 | A unilateral smile is diluted by the other side. |
| Brow lift | `0.50 browInnerUp + 0.50 pair(browOuterUp) − 0.45 pair(browDown)` | 0.23 | Inner and outer motion can cancel the downward term. |
| Jaw opening | `jawOpen` | 0.18 | Speech can dominate this channel. |
| Lid closure | `pair(eyeBlink) + 0.35 pair(eyeSquint) − 0.50 pair(eyeWide)` | 0.17 | A blink, squint and downward gaze can look similar in a small inset. |
| Lip rounding | `0.65 mouthPucker + 0.35 mouthFunnel` | 0.12 | The coefficients can respond to pronunciation and viewing angle. |

**Why those signs?** Both inner and outer brow raises increase the green line. Drawing the brows down reduces it. Blinks and squints increase the blue line, while wide eyes lower it. I chose closure as the positive direction because it places short blinks above the baseline as peaks. Puckering and funneling both contribute to rounding. The signs are interpretable. The precise multipliers are hand-set heuristics.

**Why these weights?** I gave mouth corners and brows a combined 53% because the target was expressive variation during narration. An open mouth occurs on nearly every phrase. Treating jaw change as the main signal would have rewarded articulation. Lip rounding had the smallest weight because it was often near zero. No human training labels, loss minimization, or calibration study produced those five weights. I did not test whether a different set of weights would agree better with human viewers.

This display does not measure muscle activation, eyebrow height in millimetres, eyelid aperture in pixels or the probability of an emotion. A negative raw brow score occurs when the downward term dominates. Two different movements can yield the same composite score. The choice to average sides sacrifices asymmetry. You can recover more of it in the original 5 Hz left and right fields, or inspect the mesh. The 30 Hz cache stores only five composite values and the projected coordinates.

### 3.3 The candidates we left out

Head pose is useful for rejecting unstable detections. Including it in the score would favor a turn toward a second monitor. Eye direction can be informative, but the inset often shows the presenter reading a screen. The landmark box on the face is only about 120 pixels wide in many samples. I did not try to estimate a gaze target.

An alternative would be to align eye corners, divide lip and lid distances by interocular distance and track those dimensionless ratios. That would make some geometric quantities easier to audit, but foreshortening and occlusion would still matter. This is a retrospective comparison. I did not run a geometric baseline, an optical-flow benchmark or a human preference study.

The strongest simplifying assumption was that the lower-right face belonged to the host. No face recognition or identity enrollment was performed. The code re-detects a face in each sampled image. In this particular film, the fixed camera layout does much of the work people might otherwise attribute to an intelligent tracker.

## 4. The central problem — how do you rank a change of expression?

Imagine two 30-second clips. In A the presenter opens his mouth wide, stays that way, then closes it. In B his mouth opens less, but his eyes, brows and lips change repeatedly. A metric based on maximum jaw opening picks A. A metric based on adjacent pixel differences can prefer camera noise. Our rule asks two questions per cue. **How broad was the range? How much movement happened between observations?**

### 4.1 One inexpensive search, one detailed measurement

```text
Local recording  ·  59,587 frames
    |
    +-- survey.py   -> 72 views of the layout
    |
    +-- scan.py + measure.py   -> work/track.csv      9,932 samples
    |      |
    |      +-- rank_windows.py -> work/ranked.csv     8,431 scores
    |             |
    |             +-- export.py --preview -> four candidate grids
    |
    +-- choose start 642, then read 900 source frames twice
           |
           +-- detail.py   -> work/detail_642.npz + output/cues.csv
           |       |
           |       +-- playback.py + source -> tracked.mp4 + face-frames/
           |
           +-- export.py + picks.txt -> bijan.mp4 + frames/ + index.csv
                                      + expressions.jpg
                   |
                   +-- verify.py checks the independent exports against source
```

The diagram shows data dependencies. Some processes ran concurrently. In particular, I tried frame 642 while the scan was incomplete. Section 6 explains why that could have misled us.

[scan.py](scan.py) requests five samples per second. [measure.py](measure.py) accepts the next frame when `i == round(k × fps / rate)`. At exactly 30 fps that means source indices 0, 6, 12, …, 59,586. There are 9,932 observations. The intermediate frames still pass through the decoder. The saving is mostly in conversions and model evaluations. A fallback can add a second inference at a sampled instant.

At 5 Hz the gap between observations is 200 milliseconds. A short blink may fall between them. After selecting the interval, [detail.py](detail.py) re-runs the model on **every one** of the 900 source frames. It does not interpolate a dense trajectory between coarse observations. This recovers detail for the selected movie. It cannot give a missed blink in a rejected window a second chance to win.

### 4.2 The three rectangles that all look like “the face crop”

Image coordinates start at the upper left. NumPy indexing is row then column, so `frame[y0:y1, x0:x1]` excludes the bottom and right limits.

| Purpose | NumPy slice | Width × height | Reason |
|---|---|---:|---|
| Model input | `frame[645:1080, 1510:1920]` | 410 × 435 | Leave room for the face to move near the inset edge. |
| Separate face JPEG | `frame[696:1080, 1536:1920]` | 384 × 384 | Preserve the camera square at native pixel size. |
| Visible circle | `frame[709:1065, 1550:1906]` | 356 × 356 | Fit inside the circular border and crop away more of the game. |

The primary search passes the first rectangle to MediaPipe after OpenCV converts BGR to RGB. The initial guard accepts a landmark box wider than 70 pixels with center y greater than 700, meaning lower on the image. If that fails, the scanner tries the whole image, downscaling widths above 640 to 640 and preserving aspect ratio. It accepts a fallback width over 195 source pixels. The later ranking restriction to the bottom right effectively excludes most large, centered talking heads. This is a recording-specific detector.

The model runs with `num_faces=1`, `min_face_detection_confidence=0.42`, `min_face_presence_confidence=0.48`, `output_face_blendshapes=True` and `output_facial_transformation_matrixes=True`. The spelling `matrixes` is the API spelling. [Image mode](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker?tab=Python) is the default. We call `detect()` independently. There is no learned person association between successive frames.

For normalized landmark coordinates `(u,v)` on the inset, source pixels are `(1510 + 410u, 645 + 435v)`. On the fallback path the same calculation uses the original full-frame width and height. Otherwise a face measured in the 640-pixel thumbnail would be placed a factor of three too far left.

The code takes the extrema of all landmark x and y coordinates. Their midpoint gives the measured box center. Width and height are the coordinate spans. OpenCV's `RQDecomp3x3` decomposes the top-left 3 × 3 block of the facial transform. We store its three angles as `pitch`, `yaw` and `roll`. Two of these angles serve as coarse exclusion tests. I did not calibrate the camera or validate anatomical head angles.

When the model finds no face, the scanner writes a timestamp and leaves the measurement fields empty. The writer buffers early misses until the first detection supplies the complete set of CSV headers. Preserving those rows matters. Removing missing observations would concatenate two different parts of the film across a gap.

### 4.3 Counting candidates without dropping a frame

The second filter requires all of the following strict inequalities in full-frame pixels and estimated degrees.

```text
1560 < x < 1900       705 < y < 1035        72 < width < 260
abs(yaw) < 57         abs(pitch) < 50
```

Of 9,932 sample times, the scanner accepted 9,048 faces. Four more failed this filter, leaving 9,044 usable observations. A 30-second interval has 150 samples. It needs at least 147 valid ones. Even with 147, three consecutive misses disqualify it. Three sample slots represent 0.6 seconds at this rate. The first and last missed sample times are 0.4 seconds apart. The exact rule is the count of slots.

A fresh audit recovered this sequence.

| Test | Starts remaining |
|---|---:|
| A sliding array can contain 150 samples | 9,783 |
| The actual source can supply all 900 frames | 9,782 |
| At least 98% of the 150 observations are usable | 8,436 |
| No three consecutive misses | 8,431 |

Why does the program print `all starts 9783` while the selection notes say 9,782? The final sampled array begins at source frame 58,692. Its last sample is frame 59,586, which exists. Its final five unsampled frames would extend past the end. The extra test `start + 900 <= 59587` removes it. Equivalently, the count is `floor((59587 − 900) / 6) + 1 = 9782`.

### 4.4 The equation behind the choice

In [rank_windows.py](rank_windows.py), let `x[t,j]` be cue j at coarse time t. Compute a scale for each cue across all valid observations in the video. Here Q means a percentile of the indicated sample set.

```text
D[j] = max(0.15, Q98(x[:,j]) − Q02(x[:,j]))
z[t,j] = x[t,j] / D[j]
```

The code divides by the spread without subtracting the lower percentile. Offsets disappear in the differences that follow. This is one reason the search values can be negative or greater than one. Missing samples become NaN.

For each eligible window W and each cue j, the program computes

```text
R[W,j] = Q95(z[W,j]) − Q05(z[W,j])
M[W,j] = mean of min(1, |z[t+1,j] − z[t,j]|) over usable adjacent pairs in W
```

R discounts isolated spikes. One spectacular but erroneous measurement has limited effect on a percentile spread. M rewards repeated changes. A single jump can contribute at most one unit to its adjacent-pair term. A missing observation removes the differences on either side. The code never substitutes zero for a missing face or takes a difference across that gap. M is mean clipped step size, not a physical velocity in units per second.

A channel with a naturally high baseline variability could still dominate. We compare each window against the typical value for that channel across **eligible windows**. The weights follow the cue order in section 3.

```text
r[W,j] = R[W,j] / max(0.35, median over windows of R[:,j])
m[W,j] = M[W,j] / max(0.07, median over windows of M[:,j])
w      = [0.30, 0.23, 0.18, 0.17, 0.12]

range_index  = sum over j of w[j] × r[W,j]
motion_index = sum over j of w[j] × m[W,j]
coverage     = valid sample count / 150
score        = coverage × (0.55 × range_index + 0.45 × motion_index)
```

There are two safeguards against magnifying a nearly flat channel. The video-level minimum spread is 0.15. The denominators for typical range and motion have separate floors, 0.35 and 0.07. The first implementation used a common 0.02 denominator floor for both medians. I changed that during the scan after seeing how little rounding varied in early samples. The final run used the revised rule. I did not tune these constants against an external validation set.

Here is the part that is hard to see in the finished movie. Lip rounding had a video-wide 2nd-to-98th percentile spread of **0.037582**. Dividing by that small number would have expanded tiny fluctuations. The 0.15 floor applied to rounding and to the jaw's 0.143653 spread. Rounding's median scaled range and mean step were 0.090557 and 0.035501. Both second-stage floors applied too.

### 4.5 A complete numerical example

This is the winning window, recomputed from `work/track.csv`. “Raw span” is the 95th minus 5th percentile of the unscaled cue. The last column already includes the cue weight, range/motion mix and coverage. Display rounding explains minor discrepancies in sums.

| Cue | Raw span | R | M | r | m | Contribution |
|---|---:|---:|---:|---:|---:|---:|
| Corner lift | .805919 | .882996 | .244678 | 1.005107 | 1.270925 | .337417 |
| Brow lift | .461891 | .942051 | .147838 | 1.664433 | 1.561199 | .372135 |
| Jaw opening | .072032 | .480210 | .148616 | 1.082180 | 1.318213 | .213911 |
| Lid closure | .769648 | .978973 | .214777 | 1.541429 | 2.014314 | .298219 |
| Lip rounding | .088659 | .591062 | .127421 | 1.688748 | 1.820295 | .209753 |

The brow contribution was largest even though corner lift had the largest assigned weight. The green signal was unusually active relative to the rest of this recording. The calculation gives `1.0 × (0.55 × 1.343837 + 0.45 × 1.538500) ≈ 1.431435`. This is a dimensionless ranking score. It has no probability interpretation.

### 4.6 What “most” can honestly mean

The winning start was frame **642**. The runner-up started at frame 624, just 0.6 seconds earlier, and scored 1.429312. The two clips share 882 out of 900 frames. Showing the top four rows of the CSV would largely show the same event. I walked down the sorted list and kept another candidate only if its start was at least 900 frames from every earlier selection. This greedy rule provides diverse examples. It does not optimize a collection of clips jointly.

| Source interval | First frame | Score | Why it was worth comparing |
|---|---:|---:|---|
| 00:21.400–00:51.400 | 642 | 1.431435 | Repeated changes in corners, brows, lids and mouth shape |
| 11:35.400–12:05.400 | 20862 | 1.344883 | A much broader jaw span, with longer stretches in a similar pose |
| 31:54.400–32:24.400 | 57432 | 1.321315 | Strong step-to-step motion, one missing coarse sample |
| 14:50.800–15:20.800 | 26724 | 1.253044 | High motion index despite a smaller range index |

Astra reviewed four contact sheets. Each one used every fifteenth frame, so 60 crops represented each interval. It confirmed the first candidate. The hand briefly crossing the brow near 00:21.900 remained a warning, not a disqualifier. The selected frame indices are 642 through 1541 inclusive. The right endpoint at 00:51.400 is exclusive.

<!-- WEIGHTS -->

During the build I varied the coefficient on range and gave the balance to motion. Starts at 21.4 seconds won at 30%, 40%, 45%, 50%, 55%, 60% and 65% range. At 70% the winner jumped to 695.4 seconds. Pure motion picked 27.0 seconds. Pure range picked 697.6 seconds. The 55/45 mix captures a particular reading of the brief.

During the write-up I added a second test. I removed one cue at a time while keeping the others in their original proportions. Removing corner lift, brow lift or jaw opening left the start at 21.4 seconds. Removing lid closure moved it to 20.8. **Removing lip rounding moved it to 695.4.** A small weight can decide a close contest when the candidates differ substantially on that cue. Retaining an optional cue is a scientific choice with a visible consequence.

### 4.7 Follow frame 960 through the entire system

This is the shortest path through the code for someone who wants to understand the movie. The smile occurs at **00:32.000 in the source**, frame 960 at 30 fps. Subtract 642 to get clip offset 318. Divide by 30 to get 10.600 seconds. Add one to the offset to get the on-disk JPEG number, `frame_0319.jpg`. Divide 960 by six to find coarse sample index 160, counting from zero and excluding the CSV header.

The coarse CSV stores `mouthSmileLeft = 0.917510` and `mouthSmileRight = 0.882466`. Their average is 0.899988. The independent full-rate pass retained 0.89998773 before rounding. The four other raw cues in order are 0.06198370, 0.13418721, 0.18621988 and 0.00660164.

Now take landmark 1 on the same frame. The normalized coordinates inferred from the saved float32 positions are approximately (0.498855, 0.550600). In source pixels this is (1714.5305, 884.5110). For the wireframe the midpoint of the landmark bounding box is (1727.2618, 871.6732). The renderer subtracts that center, multiplies by a per-frame scale and adds the display center.

```text
scale = min(1.70, 297 / landmark_box_height)
point = round((source_xy − box_center) × scale + (647, 277))

x = round((1714.5305 − 1727.2618) × 1.70 + 647) = 625
y = round(( 884.5110 −  871.6732) × 1.70 + 277) = 299
```

A specific inferred point on Bijan's face now occupies pixel **(625, 299)** on the 1280 × 720 display. Repeat this transformation over all 478 points. Centering removes translation and the scale cap limits zoom. Rotation, perspective and local expression remain. A large jaw opening can change the box height and hence the scale, so the rendered mesh is unsuitable for measuring absolute distances.

### 4.8 Why the chart reads 100 when the model said 0.899988

[playback.py](playback.py) first applies a three-frame symmetric filter to each composite cue. In a run of valid detections the kernel is `[1, 2, 1] / 4`. A central sample gets twice the weight of each neighbor. For the smile at offset 318,

```text
(0.89694387 + 2 × 0.89998773 + 0.84353775) / 4 = 0.88511427
```

The low and high anchors for the corner-lift trace are **0.00006620** and **0.81679190**, the 2nd and 98th percentiles of the filtered 900-frame clip. The renderer calculates

```text
value = clip((filtered − low) / max(high − low, 0.05), 0, 1)
label = round(100 × value)
```

Here the ratio exceeds one, so the amber readout saturates at 100. The on-screen vector at that instant is **100, 60, 100, 15, 3**. Both corner lift and jaw opening read 100, even though their raw values are 0.899988 and 0.134187. The display says that each is near the top of its own observed range. You cannot compare the physical amplitudes of those two movements by comparing the bars.

| Cue | Filtered 2nd percentile | Filtered 98th percentile |
|---|---:|---:|
| Corner lift | .000066 | .816792 |
| Brow lift | −.219516 | .268440 |
| Jaw opening | .000994 | .093129 |
| Lid closure | .067494 | .864832 |
| Lip rounding | .000861 | .222740 |

Compare these numbers with the search scales in section 4.4. The search uses a video-level denominator so different candidate windows compete on a common basis. The display uses a per-clip denominator to make small movements legible. Normalizing each candidate independently before scoring would largely erase the amplitude distinction we were trying to measure.

At either end of the clip, the filter repeats the nearest endpoint. Where a neighbor is missing, the numerator ignores it and the denominator uses the sum of the remaining valid weights. If the central detection is missing the renderer leaves a gap, displays “No detection” and draws no mesh. The mesh coordinates themselves are unsmoothed. This can make the geometry twitch more than the bars.

The filter needs one future frame. More importantly, the percentiles and full chart require the rest of the clip. What looks like a live instrument is an offline playback. A live version would have to choose a causal filter, a prior calibration interval or adaptive scaling, and a timeline that only exposes observed history.

### 4.9 Painting a moving diagram without a graphics engine

The visual design has a simple reading order. First look at the photograph. Then check the mesh against it. Next read which cues are high. Finally look below to see whether the movement was fleeting or sustained. The source time above the traces and the elapsed time along the bottom deliberately answer different questions.

Pillow draws the static elements once on an RGB surface with background `#0B1119`. It places the title, labels, circular guides, rails, separators and tick marks. The main type is Segoe UI with Segoe UI Bold and Consolas. OpenCV draws the moving timestamp and numbers using Hershey Duplex. Font locations in the renderer are hard-coded to Windows.

The reference used overlapping colored areas. Separate lines let us follow several simultaneously high values without implying they add up to 100%. We assigned amber `#FFBD62` to corners, mint `#63E1BF` to brows, coral `#FF8984` to the jaw, blue `#88B7FF` to lids and violet `#C6A0FF` to rounding. The mesh highlights the lip outline in amber, eyes in blue and brows in mint. Jaw opening and rounding have their own traces. They do not have separate colored contours on the mesh.

The renderer draws all five traces once, splitting each into continuous valid runs. It copies that background for every output frame. At clip index i and cue index j, both zero-based, the playhead and the colored dot use

```text
x = round(222 + 1016 × i / 900)
y = round(530 + 34 × j − 24 × value[i,j])
```

At i = 318 the playhead is at x = 581. The corner-lift dot is at y = 506. The bar's colored length is `int(356 × value)` pixels before drawing the inclusive endpoint. The final frame sits just to the left of the 30-second mark because a 30-second clip ends immediately after frame 899.

The left circle is a 356-pixel square cut with an OpenCV mask centered at (178,178) with radius 177. It lands at canvas origin (54,99). Its center is (232,277). A fixed crop preserves natural movement of the head against the background. The center wireframe follows the face center. The two views intentionally move differently.

The mesh topology comes from MediaPipe's `FaceLandmarksConnections`. The name `FACE_LANDMARKS_TESSELATION` uses that precise spelling in the installed version. The renderer indexes the point array with 2,556 stored endpoint pairs, draws thin anti-aliased lines and 478 point markers, then draws the anatomical outlines. These are supplied connections, not 2,556 independently inferred anatomical structures. No Blender scene, 3D retopology, optical flow, WebGL, face swap or image generation was involved.

### 4.10 Encoding the picture and sound

Every frame crosses a process boundary as packed RGB bytes. One 1280 × 720 × 3 frame is 2,764,800 bytes. Multiplying by 900 gives **2,488,320,000 bytes** before compression. Python streams them into FFmpeg's standard input. It never needs a 2.49 GB intermediate movie on disk.

The following is a schematic of the actual FFmpeg call. The Python loop supplies `pipe:0`. Pasting this command by itself would leave FFmpeg waiting for raw pixels.

```text
ffmpeg -loglevel error -y
  -f rawvideo -pixel_format rgb24 -video_size 1280x720 -framerate 30 -i pipe:0
  -ss 21.4 -t 30 -i work/V8bwQmNM1Y8.mp4
  -map 0:v:0 -map 1:a:0
  -c:v libx264 -threads 4 -preset veryfast -crf 16 -pix_fmt yuv420p
  -c:a aac -b:a 160k -t 30 -movflags +faststart output/tracked.mp4
```

Input zero supplies a synthetic frame clock at 30 fps. Input one supplies the source audio beginning at 21.4 seconds. Explicit mapping prevents FFmpeg from accidentally selecting the original game picture. The final duration cap is 30 seconds. The source sound is re-encoded as AAC. `+faststart` places MP4 metadata near the front for easier playback. The program closes the pipe and waits for the encoder so the container can be finalized.

The clean export follows a separate path. [export.py](export.py) seeks to the same source time and writes both a 1080p H.264 MP4 with 192 kb/s AAC and a sequence of JPEGs using FFmpeg's `-q:v 2`. Playback separately writes camera JPEGs with OpenCV quality 96. They share numbering but come from separate decoders. This is why testing correspondence later was worth doing.

The final 12 stills use the hand-selected zero-based offsets in [picks.txt](picks.txt). The nearest usable coarse box determines a crop with side length about 1.55 times the larger face dimension. The code gives extra headroom, clamps to the image, and resizes to 300 pixels with Lanczos interpolation. Labels such as “Broad smile” were editorial descriptions chosen during visual review. No trained classifier wrote the captions.

## 5. Tools, people and code ownership

### 5.1 What we used and what we wrote

| Component | Role in this particular build |
|---|---|
| Windows, PowerShell, occasional cmd.exe | Ran local commands, located files, checked file sizes and coordinated independent processes. The later audit reported PowerShell 7.6.9. |
| Python 3.13.5, 64-bit | Drove decoding, inference, array math, layout, encoding, verification and file bookkeeping. |
| yt-dlp 2026.08.19, FFmpeg and FFprobe 7.1.1 essentials build | Selected streams, retrieved media, merged tracks, inspected timestamps, encoded outputs and decoded audio for the later audit. |
| MediaPipe 1.4.0, Face Landmarker float16 task version 1 | Supplied the pretrained detectors, coefficients, pose matrix and mesh connectivity. |
| LiteRT with XNNPACK | The logs show a CPU delegate. The model calls used the CPU without CUDA. |
| OpenCV 4.13.0 | Decoded the source, converted BGR/RGB, decomposed pose, drew masks, curves and mesh, saved and compared pictures. |
| NumPy 2.2.6 | Represented the track, created sliding windows, calculated percentiles and scores, filtered values, projected points and saved compressed arrays. |
| Pillow 11.0.0 | Drew static typography and candidate sheets, checked the JPEG files and prepared the final contact sheet. |
| Python standard library | `pathlib`, `csv`, `time`, `argparse`, `subprocess`, `json` and `urllib.request` handled paths, data exchange, timing, arguments and processes. |
| Local shell, patch and image inspection tools | Wrote the scripts, ran jobs, read the logs and reviewed the reference, layouts, candidate sheets and decoded result. |
| Web lookup, YouTube oEmbed and later metadata checks | Checked titles, tool behavior, copyright guidance and publication constraints. |
| Python-Markdown 3.8.2 and plain browser JavaScript | Added during documentation to render this same narrative with a local player and a live weighting experiment. They have no role in the MP4. |

The original environment already had NumPy, OpenCV, SciPy, Pillow, PyAV, ONNX Runtime and PyTorch. The main pipeline did not need SciPy, PyAV, ONNX Runtime or PyTorch. MediaPipe was absent. I installed `mediapipe`, `absl-py` and `flatbuffers` with `--no-deps --target work/lib`. That worked by borrowing other packages from the existing interpreter. It was a shortcut. It would be a poor recipe for a clean machine.

The original local copy of FlatBuffers was 26.12.11. MediaPipe's metadata requests `flatbuffers~=25.9`. The fresh installation for this write-up resolves the declared dependencies, including FlatBuffers 25.12.19 at test time. The original machine exposed both ordinary and headless OpenCV distributions. The new [requirements.txt](requirements.txt) selects the contrib distribution required by MediaPipe. It provides the same `cv2` import. Do not layer competing OpenCV wheels into the new environment.

### 5.2 Who did what

The brief specified the reference, target, model and duration. No one had to mark the face, label training images or approve individual frames.

I coordinated the build in Codex. I acquired and probed the sources, made the survey sheets, wrote the detection and ranking logic, produced the dense measurement cache and tracking renderer, and wrote the verification and selection notes. I also performed the later audit and assembled this account. No external advisor reviewed the computer vision.

I delegated to one explicitly requested agent, **GPT-6.3 Astra** (`gpt-6.3-astra`). It read the brief, prepared [export.py](export.py), reviewed the four strongest nonoverlapping candidate sheets, confirmed frame 642, chose the contact-sheet moments and labels, and ran and checked the original-composition export. No custom reasoning setting or paid inference endpoint was configured by the scripts. The task is reproducible without calling Astra again once the decisions are recorded.

MediaPipe performed the repeated image inference. Astra's role was programming and visual judgment. I wrote the cue formulas, the normalization and selection rule, the graphic composition and synchronization around existing libraries. The actual learned weights, the mesh topology, the codec, the source footage and the reference concept have other authors. No part of the result requires claiming we invented facial landmark detection.

The original build followed the reference and the brief. No separate design system or animation skill supplied the layout. The requested Claude Code `/dev-journey` skill governed this retrospective, including the failure log and reproducibility checks. The reader uses the same dark palette as the visualization.

## 6. What went wrong, what nearly went wrong, and how we recovered

### 6.1 A model discovery mistake

I initially reported that I had not found a way to invoke Astra. The shell executable search did not answer the right question. The agent model inventory listed `gpt-6.3-astra`. I corrected the update and assigned the requested work there. A model available through an agent service need not exist on the local PATH.

### 6.2 A failed lookup and a noisy download

The first web call tried to read the wrong property and printed `undefined`. The next returned `Internal Error ()` and reported that each watch URL “is not accessible via this tool.” Those failures said something about the retrieval route. They supplied no evidence that either recording was gone.

The local downloader printed these warnings during the run. I retain the diagnostic text without the network addresses printed by FFmpeg.

```text
RequestsDependencyWarning: urllib3 (2.2.3) or chardet (7.7.0)/charset_normalizer (3.4.0) doesn't match a supported version!
WARNING: Your yt-dlp version (2026.08.19) is older than 90 days!
WARNING: [youtube] No supported JavaScript runtime could be found. Only deno is enabled by default; to use another runtime add  --js-runtimes RUNTIME[:PATH]  to your command/config. YouTube extraction without a JS runtime has been deprecated, and some formats may be missing. See  https://github.com/yt-dlp/yt-dlp/wiki/EJS  for details on installing one
```

The requested streams were available on this occasion. I did not repair the host-wide dependency mismatch or prove that the same stream selection would work later. The saved local inputs and hashes are much more useful for an exact rerun than a promise about a changing website.

An early process diagnostic also failed with `ERROR: Invalid argument/option - 'eq'.` A quoted `tasklist` filter did not survive the shell invocation. I switched to PowerShell process inspection. The runtime also reported a time-zone fallback. Media timing here comes from frame indices and media timestamps. I saw no time-zone dependency in the measurements.

### 6.3 An empty detection that made sense

A full-frame test on the opening returned `None`. A tiny inset at the edge of a 1920-pixel-wide game, or a rear view of the driver, is a poor test of frontal face inference. The survey explained why the first samples were blank. Restricting inference to the inset increased the fraction of the model input occupied by the face. I kept the early blank rows. I did not fabricate detections by extending the first valid face backwards.

### 6.4 Readers outran their writers

Several shell jobs took long enough for other commands to overtake them. I asked to see `work/SRUtyfs-cD8.jpg` before the survey finished. The viewer returned `The system cannot find the file specified. (os error 2)`. A preview of the track similarly produced `Cannot find path` for `work/track.csv` and `because it does not exist.` The later listing and successful reads settled both.

I made the same mistake again when starting the renderer before the dense pass had finished.

```text
FileNotFoundError: [Errno 2] No such file or directory: 'work/detail_642.npz'
```

The dense job finished with `Frame coverage 900 of 900; missing []`. I re-ran `python playback.py 642 --preview` and inspected the test at offset 310. The underlying model had been fine. The reader was early.

The output MP4 also appeared once with a length of zero while FFmpeg still had it open. File existence is a weak readiness test. In the reproduction sequence I wait for each process to exit successfully and verify its output before proceeding. A sturdier implementation would write to a temporary filename, close it, validate it, then rename it atomically.

### 6.5 The first winner was premature

An early run of the ranker saw only 589 samples through 117.6 seconds. It reported 366 eligible windows. Frame 642 led with a provisional score near 1.319. I used it to test the renderer while the rest of the recording was still processing.

That was a useful shortcut and a dangerous source of confirmation bias. Percentile denominators and medians were still changing. I also changed the small-denominator safeguards. I reran ranking after the final sample at 1,986.2 seconds, compared nonoverlapping alternatives and had Astra review the visual evidence. Frame 642 won again at 1.431435. Its early win was luck. Only the complete run supports the reported ranking.

The two original dense runs for frame 642 used the same cache name. That could have let a reader observe the first completed file while the second pass was running. The later independent reproduction and comparison of shared sample times provide stronger evidence than the existence of the cache.

### 6.6 The brow peak may be a hand

At source time **00:21.800**, just 12 frames into the clip, the raw brow value reaches about 0.36167, its maximum. A hand touches the brow around 00:21.900. The display still says 100 for the brow at offset 12. A detected face is no guarantee that the brow was visible. A model may infer a plausible landmark through an obstruction. We did not manually repair that point or discard the interval after seeing the result.

A cleaner experiment would flag hand overlap and compare ranks with those observations masked. It would also ask several viewers to mark expressive intervals with no access to the computed ranking. I did neither during the original search. The selection is an engineering result under a stated rule.

### 6.7 Lost execution state and the difference between failure and uncertainty

When collecting final checks I received `gRPC code-mode host timed out waiting for execution outcome response`, then `The exec runtime was replaced. Stored values and running cells were lost. Prior external tool operations may have completed; inspect their results before retrying.`

The external verification job had completed. Reading its existing session returned the frame comparisons and the final PASS line. The output directory and the decoded preview agreed. I avoided relaunching all the encoders merely because a control channel had failed.

### 6.8 Cost, time and things that happened to work

The full original scan reported **331.929825 seconds**, about 5 minutes 32 seconds to examine 33 minutes 6 seconds of source. That is about six times source playback speed for this particular scan. It excludes acquisition, candidate review, the dense pass, rendering, tool startup and the later audit. I have no reliable end-to-end stopwatch for the entire conversation.

The original task bundle used 3,758,596 bytes. The dense NPZ used 2,856,684 bytes. The selected original-composition file used 11,422,457 bytes. The tracked render used 8,733,253 bytes. The 1,806 files in the original output directory totaled 291,144,534 bytes. The local libraries and source files are additional. Exporting individual JPEGs accounted for most of the output footprint.

No payment screen, API key entry, rate-limit response, credit exhaustion or quota reset was observed. The model and coding session may have consumed account allowance. Their token count and financial cost were not available. Local execution still consumes CPU, electricity, bandwidth and storage.

## 7. Verification — can the numbers and pictures be challenged?

### 7.1 Checks made before delivery

Astra checked both the chosen crop sequence and the comparison sheets. I examined the source layout, the reference sheet, the rendered graphics and a decoded frame from the finished movie. One detail worth checking is the sudden change from a broad smile at 00:32.000 to brows drawn inward at 00:33.900 and one narrowed eye at 00:34.900. Those events were visible in the original cropped pictures as well as in the mesh.

[verify.py](verify.py) checks dimensions, 30/1 frame rate, 900 frames, video and audio duration, matching frame IDs, the full sequence of filenames, and 900 decoded 384 × 384 face crops. [export.py](export.py) checks each full-size JPEG's size and calls Pillow's file verifier. A header check alone cannot guarantee pixel content.

I used the same patch of the face in four representations. In the original image the patch spans rows 768 through 979 and columns 1620 through 1829. The corresponding inset JPEG starts at row 72, column 84. The tracked display starts at row 158, column 124. Those last coordinates follow from subtracting the visible crop origin and adding its canvas origin. This tests the crop math and timing together.

The following are means of absolute differences over the 212 × 210 patch and all three 8-bit channels. The acceptance bound in the script is 8. Lossy JPEG and H.264 compression mean an exact byte match would be inappropriate.

| Clip offset | Full JPEG | Camera JPEG | Clean MP4 | Tracked MP4 |
|---:|---:|---:|---:|---:|
| 0 | 1.73 | .98 | 1.41 | 1.82 |
| 200 | 1.76 | 1.01 | 1.65 | 1.94 |
| 450 | 1.79 | 1.05 | 1.64 | 1.92 |
| 705 | 1.74 | 1.00 | 1.56 | 1.96 |
| 899 | 1.73 | .98 | 1.69 | 2.02 |

Both MP4s had **30.000000 seconds of video and audio**. The clean version was 1920 × 1080. The visualization was 1280 × 720. The final verification line was `PASS 642 00:21.400 00:51.400 900`.

### 7.2 New tests added for this account

I wanted the article to survive more scrutiny than the initial five checks allowed. These are retrospective tests, not steps that selected the clip.

1. **Recalculate the ranking.** [journey/audit.py](journey/audit.py) reads the CSV and recomputes validity, cue combinations, spans, step sizes, denominators and weighted scores without importing the production ranking function. The order of all 8,431 start frames matched. Every score agreed to the six-decimal precision of the saved CSV. The two implementations share the same design assumptions, so this tests implementation consistency.
2. **Check the two passes against each other.** The 150 coarse observations within the winner coincide with every sixth frame of the dense pass. The largest absolute difference among the five cues across those times was below 0.00000064. The scanner rounded individual coefficients to six decimals before writing the CSV.
3. **Inspect all 900 image correspondences.** [journey/check_media.py](journey/check_media.py) captures the extended check. Maximum patch mean errors were 1.8412 for full JPEGs, 1.0944 for camera JPEGs, 2.0467 for the clean movie and 2.2504 for the tracking movie. The last maximum occurred at offset 819. This verifies the camera view. It does not measure the accuracy of all 478 mesh points.
4. **Check audio content independently of duration.** I decoded audio to mono at 16 kHz. The expected segment is `source[342400:822400]`. The Pearson correlations with those 480,000 samples were 0.999897 for the visualization and 0.999957 for the clean movie. A cross-correlation search over ±1,600 samples peaked at zero lag for both. That is a useful alignment check for this recording. It cannot certify every local phoneme-to-lip relationship.
5. **Test the dependency recipe.** A new Python virtual environment passed `pip check`. A fresh model invocation at source frame 960 produced 478 points, 52 coefficients and the same five rounded cue values as the original. I ran a second build in a separate folder to keep the original work intact. Both MP4s, the complete ranking CSV and the dense cue CSV matched the original SHA-256 hashes byte for byte.

The second scan took 481.08 seconds inside the scanner. Wall times for separate processes, including startup, were 495.66 s for scanning, 6.71 s for ranking, 34.18 s for the dense pass, 32.08 s for the clean export and contact sheet, 53.08 s for rendering and 8.49 s for verification. Total wall time for those six processes was about 10 minutes 30 seconds. I reused the exact source and model files on the same computer. This tests the clean environment on that machine, not cross-platform determinism.

The interactive edition came last. I used Playwright with local Chrome to check video duration, frame stepping, ranking controls, section navigation and page widths of 1,360 and 390 pixels. The first screenshots showed that the native player controls covered the lower traces while paused. I moved playback controls below the frame in the scripted view. The static chart on GitHub uses the same scaled measurements as the player.

### 7.3 Fingerprints of this run

The original model and media fingerprints below are SHA-256 digests. They identify the byte streams I checked. Different encoders or a new source transcode may change the file hashes while preserving the selected interval.

```text
64184E229B263107BC2B804C6625DB1341FF2BB731874B0BCC2FE6544E0BC9FF  work/face_landmarker.task
597A56B54E2FC48569CA9E0D44E20E0760942EB368C0E0FAD35BEEB8A460A459  work/V8bwQmNM1Y8.mp4
E17325B35EFEF902A9CE3FD53AA9E459B1D943969E07D1D414D5221D141DCF7C  output/tracked.mp4
1824CC3358BEEE6F943201A3AED3B9C617EF2AA694F42296465FA61B86A8C748  output/bijan.mp4
```

## 8. Where things stand — running it yourself

### 8.1 What is public and what stays local

The [repository](https://github.com/az9713/gpt-6.3-astra-multimodal-emotion-analysis) contains two annotated movies. [Phase 1](output/tracked.mp4) shows facial tracking. [Phase 2](output/multimodal.mp4) adds voice traces and interpretations of 17 passages. Both share the same frame numbers and soundtrack. The [multimodal chapter](MULTIMODAL.md) documents the additional measurements, reviewed speech acts, decision rules and timing tests. Its [public rebuild](MULTIMODAL.md#reproduce-the-published-analysis) starts from the published Phase 1 movie and reader.

The [interactive edition](https://az9713.github.io/gpt-6.3-astra-multimodal-emotion-analysis/DEVELOPMENT-JOURNEY.html) works on GitHub Pages and offline in a complete checkout. The [README](README.md) links to both players and embeds the tracking movie using a GitHub attachment. The [original request](README.txt) and [12 offsets](picks.txt) document the first experiment.

Both published movies include Bijan Bowen's identifiable face and the original soundtrack. The project does not claim rights to that media. I found no affirmative reuse license in the metadata or description I checked. Attribution and a 30-second duration do not guarantee permission. The [U.S. Copyright Office](https://www.copyright.gov/fair-use/) explains why fair use turns on the particular purpose, nature, amount and market effect of the use. Public distribution and private analysis deserve separate consideration. No permission from the source rights holders was verified in this session.

The local folder has more material. `work/` contains both media inputs, the model, libraries, surveys, candidate sheets, logs or intermediates where retained, `track.csv`, `ranked.csv`, `detail_642.npz` and the decoded check image. The individual full frames, face crops, `output/bijan.mp4`, `output/expressions.jpg`, `output/index.csv`, `output/cues.csv` and `output/selection.md` remain local. Only the two annotated movies are published under `output/`.

The folder initially returned `fatal: not a git repository (or any of the parent directories): .git`. I initialized a main branch, set a repository-local GitHub noreply identity and wrote the exclusions before staging anything. I used an explicit file list for publication. The [GitHub file-size limit](https://docs.github.com/en/repositories/working-with-files/managing-large-files-on-github) would have rejected the full source in an ordinary Git push. Source media was never required in the public history.

The original prompt stays intact. [notes.py](notes.py) produces a local summary after the analysis. The hand-written sensitivity and occlusion paragraphs in the original local notes were added afterward. Rerunning that generator overwrites its local Markdown and does not recreate those additions. This account preserves both findings. No separate handoff, model memory or private transcript is needed to read it.

### 8.2 Reproduce this exact case in a scratch checkout

Playback of the existing demonstration requires no model or installation. Rebuilding Phase 1 requires the correct input file and permission to use it. **Use a separate checkout.** The original build scripts overwrite named outputs, including the tracked MP4. Do not run the export steps in the only copy of a movie you need to preserve.

These commands assume 64-bit Windows, Python 3.13, FFmpeg with libx264 and AAC, FFprobe, and the Segoe UI and Consolas fonts used in [playback.py](playback.py). Start in the repository root. The first block obtains the public model asset, not a YouTube recording.

```powershell
python -m venv .venv
$python = '.\.venv\Scripts\python.exe'
& $python -m pip install -r requirements.txt
& $python -m pip check
Get-Command ffmpeg,ffprobe
New-Item -ItemType Directory -Force -Path work | Out-Null
Invoke-WebRequest -Uri 'https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task' -OutFile 'work/face_landmarker.task'
Get-FileHash work/face_landmarker.task -Algorithm SHA256
```

Check the hash against section 7.3. A stale `work/lib` can take precedence over your new packages because the original scripts prepend that directory to `sys.path`. A clean checkout avoids this. Run Python with assertions enabled. Some original checks and even the face JPEG write are inside `assert` expressions. With `python -O` the interpreter removes them.

Place the authorized local source at `work/V8bwQmNM1Y8.mp4`. Confirm its dimensions, frame count and time base with the command in section 2.2. The reference excerpt is optional. The survey only tries to read it if you pass `ref`.

```powershell
& $python survey.py source
& $python -u scan.py
& $python rank_windows.py
Get-Content work/ranked.csv -TotalCount 5
& $python export.py work/track.csv 642 20862 57432 26724 --preview
```

Wait for the scanner to finish. Expect 9,932 sample rows plus a header. Review the sheets in `work/look_*.jpg` and confirm the first row of the ranked CSV. If it differs, check the input and environment before reusing the fixed offsets below. For this run the chosen start is **642**, an absolute frame number.

```powershell
& $python detail.py 642
& $python playback.py 642 --preview
& $python export.py work/track.csv 642 --picks picks.txt
& $python playback.py 642
& $python verify.py
& $python journey/audit.py
& $python journey/check_media.py
```

The preview command writes `work/test15.jpg`, `work/test310.jpg` and `work/test590.jpg`. Inspect the eyes, lip contour, clock and traces before starting the full encode. The following are optional after the main run. They regenerate local notes and this reader edition from the local measurements.

```powershell
& $python notes.py 642
& $python journey/reader.py
```

The dense cache contains `xy` of shape (900,478,2) stored as float32, a `values` array of shape (900,5) with the unscaled cues, and a scalar `start`. The CSV rounds the five cues to five decimals. Use the NPZ rather than re-reading rounded CSV fields when investigating a one-pixel discrepancy in a graph.

### 8.3 What changes for a different YouTube URL?

This is the part I would insist on teaching before someone renamed another MP4 and ran the scripts. **This repository captures a case study. It is not a universal URL-in, movie-out application.** The transferable method starts with observing how the new video was edited.

1. Identify the creator, isolate the recording ID from playback parameters and obtain an authorized local copy. Check its pixel dimensions, rotation, temporal sampling and sound streams. Save the source fingerprint.
2. Make a time-labelled survey. Mark where the presenter appears, disappears or changes size. Inspect individual examples around each layout transition. A full-screen presenter requires a different search area from a small circular inset.
3. Centralize the source file, host label, active region, display circle, output size, source fps and duration in a recording-specific configuration. In this build those assumptions are scattered across [survey.py](survey.py), [scan.py](scan.py), [rank_windows.py](rank_windows.py), [detail.py](detail.py), [playback.py](playback.py), [export.py](export.py), [notes.py](notes.py) and [verify.py](verify.py). The two audit programs also assume the original recording.
4. Replace the region and its acceptance bounds together. In particular, changing the rectangle in `scan.py` while leaving `1560 < x < 1900` in the ranker will reject a host who appears on the left. Derive projection dimensions from the actual crop. Update the verification patch as well.
5. If the inset moves, use a per-shot box or a detector with temporal association. When several people appear, review a host-specific track. A one-face detector can silently switch to a guest. Preserve gaps when the subject disappears.
6. For constant-rate material recompute frame counts, sampling indices and the correct end condition. For variable-rate material index decoded presentation timestamps and define the interval in seconds. The current `s//6`, fixed 30 fps, fixed 900 frames and `59587` belong to this recording alone.
7. Inspect the distribution of each channel on valid frames before setting floors. A more rigorous comparison would fix the rule first, measure a second video without retuning, and compare the result with blind human rankings. Retain left and right measurements separately if winks or asymmetric movements matter.
8. Review candidates, choose new contact-sheet offsets, update the title and attribution, then validate the output against independent source decodes. Change the audio mapping if there is no audio track. For a public example, choose footage with suitable rights from the outset.

The most useful next experiment would be to film a short, consented calibration sequence. Hold a neutral expression, turn the head without speaking, speak with minimal brow movement, then repeat with deliberate brow raises and one-eye closures. Include a controlled hand occlusion. A good result would let us measure how much each cue responds to its intended action and how much it leaks into the others. That would tell us more about this tracker than another attractive thirty seconds.

The finished movie already answers the original practical question. Its **exact start time** answers a narrower mathematical one. It tells us which eligible window maximized this particular rule on this copy of the recording. The distinction is the most important thing to keep when adapting the project.

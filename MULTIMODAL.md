# GPT-6.3 Astra · Multimodal Emotion Analysis

**Development journey · Phase 2 · 13 December 2026**<br>
**Brief** · “in addition to facing tracking, i want you to add emotion analysis. for example, label bijan as surprised, disappointed etc.”<br>
**Render** · [output/multimodal.mp4](output/multimodal.mp4) · 1280 × 1000 · 30 fps · 900 frames · stereo

[Compare the readings](#what-changed-in-those-thirty-seconds) · [Follow the rules](#how-the-three-readings-are-produced) · [Inspect the data](#audit-the-published-results) · [Rebuild the analysis](#reproduce-the-published-analysis)

The question here is **how a delivery might sound and look to an observer**. The code measures movements and acoustic features. I reviewed the speech and wrote the rules that turn those measurements into proposed readings. The study has no independent labels for the speaker’s feelings.

## How a raised brow became a question

Pause at **27.70 seconds**. Try the picture first, with the sound muted. Bijan raises his eyebrows and opens his mouth. On the original face display, both movements are near the top of their respective scales somewhere in this passage. Surprise seems plausible.

Now turn the sound up. The voice jumps in pitch, which initially makes that reading more attractive. Then rewind to **25.60**. Listen for a short aside, a gap and the beginning of a thought about how people responded. The speaker is getting a sentence going again. The same brow lift could be punctuation. Our combined reading is **Emphatic**, and you can hear why you might disagree.

[Open the interactive comparison](https://az9713.github.io/gpt-6.3-astra-multimodal-emotion-analysis/DEVELOPMENT-JOURNEY.html#multimodal) · [Play the second movie](output/multimodal.mp4) · [Inspect the data](multimodal/analysis.json)

The first experiment asked which 30 seconds had the most facial movement under a stated rule. The follow-up asks how our interpretation changes as we recover the sound and the surrounding words. I kept the exact same excerpt of [Bijan Bowen’s video](https://www.youtube.com/watch?v=V8bwQmNM1Y8&t=21s). Choosing a fresh excerpt for each comparison would have changed the evidence along with the method.

## What changed in those thirty seconds?

I divided the clip into **17 passages**. Each has three readings. The first uses facial motion. The second adds pitch, recording level, the fraction of frames with measurable pitch and approximate speech rate. The third also uses an annotation of what the speaker is doing with his words and any visible obstruction. Read down each column to follow the performance. Read across a row to see what changes the interpretation.

| Clip start | Passage | Face | Add voice | Add context |
|---|---|---|---|---|
| 0.00 s | occlusion | Surprised | Emphatic | Unclear |
| 1.03 s | setup | Focused | Focused | Focused |
| 2.97 s | setup | Focused | Focused | Focused |
| 5.23 s | objection | Amused | Skeptical | Skeptical |
| 6.63 s | objection | Focused | Skeptical | Skeptical |
| 8.67 s | punchline | Amused | Amused | Amused |
| 10.03 s | pivot | Amused | Animated | Amused |
| 11.50 s | recount | Focused | Focused | Unclear |
| 13.03 s | correction | Skeptical | Skeptical | Wry |
| 14.17 s | explanation | Amused | Amused | Unclear |
| 16.50 s | duration | Amused | Amused | Emphatic |
| 18.23 s | explanation | Focused | Skeptical | Focused |
| 20.80 s | technical | Surprised | Emphatic | Unclear |
| 23.03 s | recommendation | Surprised | Emphatic | Focused |
| 25.60 s | aside | Neutral | Subdued | Neutral |
| 26.83 s | restart | Surprised | Surprised | Emphatic |
| 28.60 s | cutoff | Neutral | Neutral | Unclear |

Adding voice changed **8 of 17** readings. Adding the reviewed context changed **12 of 17** from the voice stage. The first and last readings differed in **11 of 17**, covering **575 frames** or **19.17 seconds**. A change can cancel out. At 10.03 seconds the path is Amused → Animated → Amused. These counts measure disagreement between three sets of rules. There is no accuracy score here.

The final distribution was Focused (4), Amused (2), Skeptical (2), Emphatic (2), Wry (1), Neutral (1) and Unclear (5). The five Unclear passages span 256 frames, or **8.53 seconds**. They cover an obstructed face, an anecdote with ambiguous delivery, a smile crossing a topic change, articulation during technical speech and a sentence cut short. All five count toward the 11 changes. The other six changes switch between named readings.

### How to read the player

Choose **Pitch jump**. The video pauses at clip frame 831, which corresponds to source frame 1473 or 49.10 seconds in the original recording. The cursor crosses five facial traces and two audio traces. The figures beneath the slider refer to that instant. Use the arrow keys on the slider to step one frame at a time.

The comparison alongside the movie applies to the **entire passage** containing that frame. In the selector, choose the interval starting at 26.83 seconds, then play through the final cut. Watch when the caption changes. It stays in place through gaps in voicing because the rule sees the whole sentence fragment. The standalone MP4 carries the final reading. The interactive page exposes the two intermediate readings as well.

### Why so few of the proposed emotions?

The design list included amused, delighted, excited, pleased, surprised, curious, puzzled, skeptical, disappointed, frustrated, concerned, startled, focused and neutral. That list was a brainstorming aid. I implemented only distinctions that I could explain for this performance, and added delivery words such as **wry** and **emphatic**. Animated and Subdued appear in the intermediate pass. A new clip would need a different review.

Take disappointment. A lower pitch and a glance down could accompany reading a note. A statement about an expectation followed by an adverse outcome would give a reviewer something more specific to examine. I found insufficient evidence here to build a disappointment rule. **Surprised** appears four times in the face column and disappears in the last. That is a consequence of these rules, and tells us nothing certain about what Bijan experienced.

This distinction matters even with several sensors. [Barrett and colleagues’ review of facial expressions](https://pmc.ncbi.nlm.nih.gov/articles/PMC6640856/) discusses the variation in how people move their faces across situations. This experiment describes how a performance might come across to an observer. No one asked the speaker to report his feelings. There are no validated emotion probabilities.

## From a YouTube URL to seven synchronized traces

The [first chapter](DEVELOPMENT-JOURNEY.md) follows the URL through the layout survey, the 5 Hz candidate search, the 30 fps pass and the original movie. Phase 2 starts with that movie. A reader who already has the public checkout can repeat the second experiment without fetching the source video, recovering facial landmarks or running the original face network.

### One clock for three kinds of evidence

Frame zero of the movie is source frame 642, or 21.400 seconds. For a clip frame i, the source time is (642 + i) / 30. Video frame i covers the half-open interval from i / 30 up to (i + 1) / 30. An event on a boundary belongs to the new interval. Only **the clip clock** is used for the sound analysis because the movie has already been trimmed. Subtracting another 21.4 seconds would move the voice out of alignment.

The MP4, the HTML reader and the speech annotations have different jobs. [signals.py](multimodal/signals.py) checks the SHA-256 digest of the original tracking movie before decoding. It recovers the 900 × 5 array of rounded display values from the first reader. [analyze.py](multimodal/analyze.py) combines those measurements with the audio and stores the result in [analysis.json](multimodal/analysis.json). The web page and movie renderer read the same records. Neither independently invents a label during playback.

### The face

The five numbers in each frame are corner lift, brow lift, jaw opening, lid closure and lip rounding, in that order. Phase 1 derived them from MediaPipe blendshapes, smoothed the curves and scaled each cue within this particular clip. A value of 100 marks the display ceiling. It does not mean 100 percent probability, muscle activation or physical displacement. A 50 in the brow channel need not be as perceptually large as a 50 in the jaw channel.

I used the same rounded values a reader sees on the screen. For each passage I stored the mean and peak of all five channels. A peak can capture a quick accent, but a single tracking error can also dominate it. A mean is less vulnerable to a single bad frame, at the cost of blurring an eyebrow flash. Lip rounding stays visible as a check on articulation. I left it out of the automatic rules because speaking changes the lips so strongly. The description of one eye narrowing comes from visual review. The averaged lid channel cannot identify the side.

### The voice

First FFmpeg decodes the stereo AAC track to one channel of floating-point samples at 16,000 Hz. The script takes the first 480,000 samples to match the exact video duration. This copy exists in memory for measurement. The exported movie retains the original stereo track.

1. **Estimate pitch.** [Parselmouth](https://parselmouth.readthedocs.io/en/stable/api_reference.html) exposes Praat’s [autocorrelation pitch estimator](https://praat.org/manual/Sound__To_Pitch__raw_autocorrelation____.html). Roughly, it looks for a lag at which the waveform resembles a delayed copy of itself. A period of 0.005 seconds corresponds to 200 Hz. I set a 10 ms step and a search range of 75–360 Hz for this recording. This can miss real pitch outside the range. Period doubling, halving and background sounds can also produce incorrect estimates.
2. **Put pitch on the video clock.** For each frame I keep the median of its positive estimates when at least two are available and round to 0.1 Hz. Otherwise I record a null and break the plotted line. The pitch estimate uses neighboring audio, so adjacent video bins are correlated. A gap could be a pause, a consonant or estimator failure. It is never plotted as a dive to zero.
3. **Choose a reference.** The clip has 582 qualifying frames out of 900. Their median is 160.4 Hz. For a passage I compute the median of its qualifying frames and use 12 × log₂(passage median / 160.4) to express the shift in semitones. Doubling the frequency gives 12 semitones. The reference describes these thirty seconds only.
4. **Measure recording level separately.** A 50 ms window centered on each frame supplies up to 800 samples, clipped at the ends. The value is 10 × log₁₀(max(10⁻¹², mean of squared samples)), with unit digital amplitude as the reference. The passage value is the median over **all** its frames, including quiet gaps. The picture limits the plotted range to −60 through 0 dBFS. The JSON keeps the measured values. Gain control, microphone distance and editing all affect this number.

Pitch answers how quickly a periodic component repeats. Level describes the strength of the recorded waveform. The speaker can resume in a high register after a long pause and still have a low median level over the entire passage. This is exactly what happens near the end.

### Words, pauses and the limits of transcription

I ran [faster-whisper](https://github.com/SYSTRAN/faster-whisper) locally with the English base model, CTranslate2 CPU inference, int8 computation, four threads, beam size 5, temperature zero and word timestamps. I used a complete [base.en snapshot](https://huggingface.co/Systran/faster-whisper-base.en) for the actual run. Its model.bin SHA-256 was `2a166925539a16005f14ff328359f9b9adb9dc4fb631bb3b227526862e93e2ef`.

The first speech model cache had broken file links. Loading the cached model failed with `huggingface_hub.errors.LocalEntryNotFoundError`. Using the complete English base model let me run the pass locally. Repeating that pass is optional because the repository includes the timestamps. I did not record a separate compute cost or a reliable end-to-end runtime for Phase 2.

The result was 110 estimated word intervals. I count each word once by putting its midpoint in the passage containing that instant. Words per second is the count divided by the **full passage duration**, including pauses. A group of eight words in 42 frames gives 8 × 30 / 42 = 5.71 words per second. This is a rough pace measure. Moving a boundary across just one word can make a big difference for a short segment.

The recognizer stretched a short linking word across roughly 26.76–27.54 seconds. At 27.30 seconds the recorded level is about −60 dBFS and pitch is missing. At frame 824, about 27.47 seconds, pitch returns at 221 Hz and the level is −14.6 dBFS. The acoustic trace is more useful here for locating the return of voicing. A word timestamp alone cannot tell us that the person was continuously speaking.

I reviewed the speech and picture together to choose passage boundaries and write short paraphrases. The transcription model supplied timings. I supplied the distinction between imagining a critic, describing a personal experience, softening a word choice and starting a sentence again. Those annotations are explicit inputs in `PHRASES`. The public JSON keeps timing pairs, paraphrases, measurements and rules’ outputs. The local word-by-word text and model files stay outside Git.

## How the three readings are produced

These are ordered, hand-written rules fitted to one clip. They run on a complete passage, including frames that come later than the current playhead. This makes the movie an offline explanation. Even the face-only pass inherits boundaries selected with sound available. It is useful for comparing which inputs change the rules, with no claim of an independent blinded experiment.

### Pass 1 · What might the facial motion alone suggest?

Use passage means unless a peak is specified. Stop at the first match. The order matters when several conditions hold simultaneously.

| Condition on the 0–100 display scale | Reading |
|---|---|
| Brow ≥ 60 and peak jaw ≥ 60 | Surprised |
| Lid closure ≥ 60 and corner lift ≥ 40 | Skeptical |
| Corner lift ≥ 45 | Amused |
| Peak brow ≥ 80 and lid closure < 25 | Surprised |
| Corner lift < 15 | Neutral |
| Brow ≤ 25 or lid closure ≤ 25 | Focused |
| Otherwise | Unclear |

The first rule can combine two movements that occurred at different instants. Phrases with large brow movement during speech are particularly easy to overread. Selecting a clip for unusually high facial variation in the first place amplifies this problem.

### Pass 2 · Does vocal delivery change the reading?

Use the shift in semitones relative to the clip median. The first applicable condition wins. Less than 20 percent voiced coverage or no usable pitch returns Unclear. Otherwise the following rules can replace the facial reading.

- A Surprised reading with a shift below +2 becomes Emphatic at three or more words per second, and Unclear at a slower pace.
- Corner lift of at least 60 and a shift of +3 or more give Animated.
- Neutral with a shift of −1 or below and a median level at or below −18 dBFS becomes Subdued.
- Brow at most 25, a shift of −1 or below and corner lift above 25 give Skeptical.
- Lid closure below 25 and at least 4.5 words per second give Focused.
- Otherwise the face reading carries forward.

The short delivery caption is computed separately. After the coverage check, a shift of at least +3 is a high burst if fewer than half the frames qualify and elevated pitch otherwise. Lower and softer takes precedence over brisk speech. A remaining shift with magnitude below 1.5 semitones counts as midrange. The thresholds are editorial choices and are applied before rounding the reported passage summaries.

### Pass 3 · Whose words are we hearing?

The final pass uses the reviewed speech act. Obstruction, a cut-off sentence, ambiguous technical articulation and insufficient voicing trigger Unclear. An imagined objection can carry a skeptical tone even when a speaker is smiling. A self-correction can make a squint read as wry. I included these rules explicitly so the reader can challenge them.

| Reviewed context | Additional evidence | Result |
|---|---|---|
| Imagined objection | Brow < 25, pitch shift below zero | Skeptical |
| Punchline or pivot | Corner lift ≥ 45 | Amused |
| Self-correction | Lid closure ≥ 60, corner lift ≥ 40 | Wry |
| Duration of a build | Peak brow ≥ 80, lid closure < 30 | Emphatic |
| Restart | Brow > 60, shift ≥ +3 | Emphatic |
| Recommendation | At least 4.5 words/s, lid closure < 25 | Focused |
| Aside | Corner lift < 15 | Neutral |
| Setup or explanation | Brow < 25 | Focused, otherwise Unclear |
| Recounting a personal incident | No extra condition | Unclear |

Otherwise the voice-stage reading carries forward. This last pass contains considerable editorial judgment. Changing the speech-act annotation alone can change the result, even if every measured number stays fixed.

## Four moments worth replaying

### 5.90 seconds · Smiling through someone else’s objection

In frames 157–198, corner lift averages 56.6 and brow lift averages 16.2. The facial pass selects Amused. Pitch is 148.8 Hz, about 1.3 semitones below the reference. The low-brow, lower-pitch rule selects Skeptical. The crucial information is grammatical. He is acting out a reaction he might have had before seeing the model. Assigning that skepticism to his present opinion would reverse the point of the anecdote.

### 10.60 seconds · A smile during a gap

The interval from frame 301 up to 345 has mean corner lift 76.5. Only 14 of 44 frames supply pitch. Those frames have a median of 227 Hz, enough to move the voice rule to Animated. The sustained smile spans the transition out of the imagined criticism. The reviewed reading returns to Amused. The original [frame study](DEVELOPMENT-JOURNEY.html#player) shows the same smile in more detail.

### 13.50 seconds · A correction in mid-thought

Between frames 391 and 424 the average lid closure is 78 and corner lift is 55. The first two passes give Skeptical. He is softening the word he just used about his own experience. The Wry reading describes how that correction comes across. A blink or ordinary speech emphasis remains possible. No acoustic feature by itself supplies the concept of a self-correction.

### 27.70 seconds · The arithmetic behind the restart

The interval [805, 858) contains 53 frames, spanning 26.833 to 28.600 seconds. The mean brow level is 80.9 and the peak jaw value is 100. The first pass proposes Surprised. Only 15 frames contain usable pitch, about 28 percent. The median of those 15 is 225.2 Hz. The shift is 12 × log₂(225.2 / 160.4) ≈ +5.9 semitones. Four word midpoints in 53 frames give 2.26 words per second. The voice rule leaves Surprised in place.

At the **individual frame** 831, the pitch is 232.5 Hz and the level is −6.6 dBFS. The **passage** median level is −39.0 dBFS because of the gap. The numerical readouts in the movie follow the frame. The comparison panel summarizes the whole passage. With a reviewed restart, mean brow above 60 and a shift above +3, the final rule chooses Emphatic. Remove the restart annotation and the same numbers leave Surprised intact.

## What I built and what came from elsewhere

| Part | Existing software | Project-specific work |
|---|---|---|
| Facial measurements | Google MediaPipe, OpenCV, NumPy | Original five cue definitions, normalization, selection and tracking display |
| Sound | FFmpeg, Praat through Parselmouth | Sample clock, pitch coverage rule, gap handling, level windows and relative pitch |
| Words | Whisper base.en, faster-whisper, CTranslate2 | Timing export, midpoint counts, passage boundaries, contextual review and caveats |
| Interpretation | Python and NumPy | Three ordered rule sets, timing sensitivity test and comparison records |
| Movie | Pillow, FFmpeg and libx264 | Frame-by-frame chart drawing, text fit checks, synchronized cursor and composition |
| Reader | Python-Markdown, HTML, CSS and browser video APIs | Two tabs, deep links, sample buttons, passage selection, scrubbing and evidence panel |

I trained no new neural network. The original visual tracking uses a pretrained face model. Whisper estimates words and times. Praat estimates a physical feature of the waveform. The judgments connecting them are visible in the Python source.

[render.py](multimodal/render.py) builds a 1280 × 280 strip below the existing 1280 × 720 picture. At frame i the new cursor sits at x = round(222 + 1016 × i / 900), using the plot above as its ruler. Every pitch gap interrupts the line. The static background and full curves are drawn once, each passage’s text is drawn once and only the moving readouts and dots need redrawing for every frame. Pillow sends RGB pixels to FFmpeg through a pipe. FFmpeg stacks, encodes H.264 video, copies the stereo AAC stream and puts the MP4 index at the front for web playback.

The result is **1280 × 1000 at 30 fps**. The top picture passes through another lossy encode. I compared the top 720 rows with the original across all 900 decoded frames. The average peak signal-to-noise ratio was 48.17 dB and the worst frame was 46.40 dB in this build. The compressed audio payload hashes match. These checks catch rendering and alignment errors. They cannot validate a reading such as Skeptical.

## Try to break the interpretation

I moved all 16 internal boundaries three frames earlier, then three frames later, keeping the beginning and end fixed. Each run recomputed the means, peaks, word counts, medians, coverage and rules. At 30 fps that is a shift of one tenth of a second in each direction. The arrays named `early` and `late` keep all three readings for each experiment.

| Reading | Unchanged under both shifts | Sensitive passage starts |
|---|---|---|
| Face | 16 of 17 | 28.60 s |
| Face and voice | 14 of 17 | 6.63, 18.23 and 28.60 s |
| With reviewed context | 17 of 17 | None |

Move the final boundary earlier and the last passage borrows a few frames from the brow raise. Its first two readings change from Neutral / Neutral to Surprised / Emphatic. The final label stays Unclear because the sentence is still cut off. This illustrates why stability can be misleading. A fixed editorial rule can make an answer stable by construction.

A stronger experiment would freeze the thresholds and measure a fresh, consented recording. Have separate reviewers examine silent video, audio with words obscured, transcript alone and the full clip, in randomized order. Let them abstain and identify quoted speech. Report agreement, abstention rate and disagreements by category on held-out speakers. Ask speakers separately for their own description if the research question concerns felt emotion. Agreement among viewers measures perceived expression.

## Audit the published results

The [analysis file](multimodal/analysis.json) separates measurements from interpretations. Use the following map to follow a frame from the movie into the data.

| Fields | Meaning |
|---|---|
| `frames`, `fps`, `sourceStart` | Clip length in frames, frames per second and first source frame. All array indices start at zero. |
| `pitch[i]`, `level[i]`, `median` | Frame pitch in Hz or null, frame level in dBFS and the clip’s median usable pitch in Hz. |
| `wordTimes` | Pairs of estimated start and end times in clip seconds. The underlying words stay local. |
| `phrases[j].start`, `end` | First included and first excluded frame. The next passage starts at the previous end. |
| `mean`, `peak` | Five values per passage in order of corner lift, brow lift, jaw opening, lid closure and lip rounding. |
| `hz`, `semitones`, `db`, `voiced` | Passage pitch median, shift from the clip median, level median and number of frames with pitch. |
| `words`, `pace`, `delivery` | Word count, words per second and the rule-generated voice description. |
| `act`, `visible`, `context`, `limit` | Reviewed speech act, visual observation, paraphrase and reason for caution. The rules use the act code. The prose helps the reader inspect it. |
| `readings`, `early`, `late` | Each list contains face, face plus voice and combined readings in that order. The latter two lists repeat the calculation after shifting the boundaries. |

This check runs from the repository root using only Python’s standard library. It reads the published numbers without running any models or changing files.

```python
import json
from pathlib import Path
from statistics import median

data = json.loads(Path("multimodal/analysis.json").read_text(encoding="utf-8"))
rows = data["phrases"]
assert [i for r in rows for i in range(r["start"], r["end"])] == list(range(data["frames"]))
changed = [r for r in rows if r["readings"][0] != r["readings"][2]]
unclear = [r for r in rows if r["readings"][2] == "Unclear"]
for group in (changed, unclear):
    frames = sum(r["end"] - r["start"] for r in group)
    print(len(group), frames, round(frames / data["fps"], 2))

i = 831
row = next(r for r in rows if r["start"] <= i < r["end"])
pitch = data["pitch"][row["start"]:row["end"]]
voiced = [v for v in pitch if v is not None]
print(data["pitch"][i], median(voiced), len(voiced), len(pitch))
print(row["readings"])
```

The first two lines of output should be `11 575 19.17` and `5 256 8.53`. They count passages, frames and seconds. The third line should be `232.5 225.2 15 53`. The last should show Surprised, Surprised and Emphatic. This audits the summaries stored in the file. The full rebuild below also checks the underlying sound and the embedded reader data.

### How to challenge a decision

Find the `restart` row in [analyze.py](multimodal/analyze.py). In a scratch copy, change just its act code to `unclassified`, leaving its starting frame, the waveform and every facial value untouched. Run `python multimodal/analyze.py` and inspect the three readings for frame 805. No context rule matches that code, so the last reading stays Surprised. The change isolates the effect of one editorial decision. The existing MP4 and reader still show the original run until rebuilt. The reference checks deliberately reject the altered result.

## Reproduce the published analysis

Start in a clean copy of the repository. The following commands overwrite the derived files. Keep the original tracking MP4, the existing HTML reader and the JSON file. They supply the audio, the rounded face traces and the word timestamps respectively. The public path needs Python, the packages below, FFmpeg and FFprobe on PATH and a Segoe UI or DejaVu Sans font. I used Python 3.13.5, NumPy 2.2.6, praat-parselmouth 0.4.7, Pillow 11.0.0, Markdown 3.8.2 and FFmpeg 7.1.1. Different font metrics and encoder versions can change the output bytes.

```powershell
python -m pip install -r multimodal/requirements.txt
python multimodal/analyze.py
python multimodal/render.py
python journey/reader.py --public
python multimodal/check.py
```

The default analysis uses the published 110 timing pairs. It recalculates sound features from the original MP4 and reruns the rules. The reader’s public mode retains the original face arrays and 8,431 rankings. It needs no unpublished camera files. The [check script](multimodal/check.py) recomputes the analysis, compares the embedded data, checks frame coverage and timing, tests the reported counts and verifies the audio and picture. It targets this reference run.

To repeat speech recognition too, run the next commands **instead of** the default analysis step, then render and rebuild the reader. The model name may trigger a download. An installed local model directory also works. The original run used faster-whisper 1.2.1 and CTranslate2 4.7.1.

```powershell
python -m pip install faster-whisper==1.2.1 ctranslate2==4.7.1
python multimodal/signals.py --transcribe base.en
python multimodal/analyze.py --fresh
```

A changed model or decoder can shift word timings and cause the reference checks to fail. Compare the timing pairs before interpreting a changed label. The fresh pass still uses the reviewed speech acts. For a different URL, follow the [source workflow](DEVELOPMENT-JOURNEY.md#8-where-things-stand--running-it-yourself) with authorized media, rebuild the clock, recheck the pitch range, separate speakers where necessary and review the new speech acts. Copying these 17 annotations onto another speaker would tell the story of the wrong video.

The two visualizations use the same credited excerpt from [Bijan Bowen](https://www.youtube.com/watch?v=V8bwQmNM1Y8&t=21s). [Creator Magic](https://www.youtube.com/watch?v=SRUtyfs-cD8&t=420s) inspired the original tracking display. Rights in the source recording remain with the rights holders.

from export import OUT,stamp
import csv,sys
start=int(sys.argv[1])
def rows(path):
    with open(path,newline='') as f:return list(csv.DictReader(f))
ranked=rows('work/ranked.csv')
assert len(rows('work/track.csv'))==9932
n=next(i for i,r in enumerate(ranked,1) if int(float(r['start_frame']))==start)
valid=sum(int(r['detected']) for r in rows(OUT/'cues.csv'))
picked=[]
table=[]
for i,r in enumerate(ranked,1):
    frame=int(float(r['start_frame']))
    if any(abs(t-frame)<900 for t in picked):continue
    picked.append(frame)
    table.append(f"| {stamp(frame)} | {stamp(frame+900)} | {float(r['score']):.3f} | {float(r['coverage']):.1%} |")
    if len(picked)==5:break
text=f"""# Bijan Bowen · 30 seconds of facial movement

The selected interval runs from **{stamp(start)} to {stamp(start+900)}** in [Bijan’s video](https://www.youtube.com/watch?v=V8bwQmNM1Y8&t={start//30}s). The end is exclusive. Source frames {start} through {start+899} use zero-based numbering. The visual reference was [Creator Magic around 7:00](https://www.youtube.com/watch?v=SRUtyfs-cD8&t=420s).

## Viewing the result

- [Tracked playback](tracked.mp4) pairs Bijan’s camera inset with a mesh and the five signals below. The moving dot on each line marks the current frame.
- [Original composition](bijan.mp4) retains the full picture and sound.
- [Contact sheet](expressions.jpg) shows 12 moments at their original source times.
- [Camera inset](face-frames/) and [full frames](frames/) each contain 900 JPEGs. Corresponding filenames identify the same instant. The inset uses the bottom-right 384 × 384 pixels without resizing. The source was already compressed.
- [Frame index](index.csv) maps each file to source and clip times. [Cue data](cues.csv) contains the unscaled estimates for every frame.

## Selection

I sampled the 33:06.233 video at 5 Hz and tested 9,782 possible 30-second intervals, advancing six source frames at a time. I used MediaPipe Face Landmarker to measure the lower-right host inset. I excluded views outside the inset, implausible face sizes and extreme head poses. Windows needed 98% usable samples and no run of three missed samples. {len(ranked):,} windows qualified. The selected window ranked {n:,} by the scoring rule below.

| Start | End | Score | Usable samples |
|---|---|---:|---:|
{chr(10).join(table)}

The table shows the five highest scores after removing overlaps with earlier rows. Scores are dimensionless. They combine the 5th-to-95th percentile range of each signal (55%) with its mean absolute change between neighboring samples (45%). The code scales the measures against typical windows, limits the influence of extreme changes, and applies a coverage penalty. Weights are 30% mouth corner lift, 23% brow lift, 18% jaw opening, 17% lid closure and 12% lip rounding. See [rank_windows.py](../rank_windows.py) for formulas and [ranked.csv](../work/ranked.csv) for every qualifying window.

## Reading the display

The second pass detected a face on {valid} of 900 frames at 30 fps. The display smooths each signal over three frames and maps its 2nd to 98th percentiles to 0–100, with a minimum spread of 0.05. Each signal has its own scale. The values describe estimated visible movement. They cannot establish what Bijan felt. Speech, blinks, head turns and the small face image can all affect the measurements. Different weights or finer search steps could select a different interval.
"""
(OUT/'selection.md').write_text(text,encoding='utf-8')
print(text)

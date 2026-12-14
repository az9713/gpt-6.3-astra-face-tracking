"""Cross-check timing, frame numbering, source match, and article data."""
import csv, json, subprocess, numpy as np, cv2
from pathlib import Path
from export import SOURCE, OUT, stamp
cv2.setNumThreads(1)
def records(name):
    with open(name,newline='') as f: return list(csv.DictReader(f))
entries=records(OUT/'index.csv')
levels=records(OUT/'cues.csv')
assert len(entries)==len(levels)==900
start=int(entries[0]['source_frame_0based'])
data=np.load(f'work/detail_{start}.npz')
assert data['start']==start
for filename,width in [('tracked.mp4',1280),('bijan.mp4',1920)]:
    streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(OUT/filename)]))['streams']
    video,= [s for s in streams if s['codec_type']=='video']
    audio,= [s for s in streams if s['codec_type']=='audio']
    assert video['width']==width and video['height']==width*9//16
    assert int(video['nb_frames'])==900 and video['avg_frame_rate']=='30/1'
    assert abs(float(video['duration'])-30)<.001 and abs(float(audio['duration'])-30)<.05
    print(filename,video['duration'],audio['duration'],video['nb_frames'],flush=True)
for d in ('frames','face-frames'):
    assert len(list((OUT/d).glob('frame_*.jpg')))==900
for j,(a,b) in enumerate(zip(entries,levels)):
    assert int(a['source_frame_0based'])==int(b['source_frame_0based'])==start+j
    assert a['source_time']==stamp(start+j)
    assert a['file']==f'frames/frame_{j+1:04d}.jpg'
    im=cv2.imread(str(OUT/'face-frames'/Path(a['file']).name))
    assert im.shape==(384,384,3)
print('paired frames verified',flush=True)
v=cv2.VideoCapture(str(SOURCE))
v.set(1,start)
plain=cv2.VideoCapture(str(OUT/'bijan.mp4'))
tracked=cv2.VideoCapture(str(OUT/'tracked.mp4'))
for j in range(900):
    for c in (v,plain,tracked): assert c.grab()
    if j not in (0,200,450,705,899):continue
    src=v.retrieve()[1][768:980,1620:1830]
    full=cv2.imread(str(OUT/entries[j]['file']))[768:980,1620:1830]
    face=cv2.imread(str(OUT/'face-frames'/Path(entries[j]['file']).name))[72:284,84:294]
    clean=plain.retrieve()[1][768:980,1620:1830]
    viz=tracked.retrieve()[1]
    tracked_face=viz[158:370,124:334]
    errors=[cv2.absdiff(src,img).mean() for img in (full,face,clean,tracked_face)]
    print(j,np.round(errors,2))
    assert max(errors)<8
    if j==450:cv2.imwrite('work/verified.jpg',viz)
print('PASS',start,stamp(start),stamp(start+900),sum(int(b['detected']) for b in levels),flush=True)

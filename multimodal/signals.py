"""Recompute voice measurements from the pinned public tracking movie."""
from pathlib import Path
import json, hashlib, subprocess, re
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MOVIE = ROOT/'output/tracked.mp4'
EXPECTED = 'e17325b35efef902a9ce3fd53aa9e459b1d943969e07d1d414d5221d141dcf7c'
FPS, N, SR = 30, 900, 16000

def verify_source():
    if hashlib.sha256(MOVIE.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError('The timing annotations refer to the original tracked.mp4 only.')

def face():
    # Reuse the five public rounded readouts. No private source recording is needed.
    html=(ROOT/'DEVELOPMENT-JOURNEY.html').read_text(encoding='utf-8')
    a=np.array(json.loads(re.search(r'\bshown=(\[\[.*?\]\]);',html)[1]))
    assert a.shape==(N,5) and a.min()>=0 and a.max()<=100
    return a

def pcm():
    verify_source()
    args=['ffmpeg','-loglevel','error','-i',str(MOVIE),'-vn','-ac','1','-ar',str(SR),'-f','f32le','-']
    a=np.frombuffer(subprocess.check_output(args),dtype='<f4')[:30*SR].astype(float)
    assert len(a)==480000 and np.isfinite(a).all()
    return a

def voice(a):
    import parselmouth as pm
    p=pm.Sound(a,SR).to_pitch_ac(time_step=.01,pitch_floor=75,pitch_ceiling=360)
    freq=p.selected_array['frequency']
    times=p.xs()
    # Aggregate over the video frame interval. Zero denotes an unvoiced Praat sample.
    pitch=[]
    level=[]
    for j in range(N):
        t=(j+.5)/FPS
        vals=freq[(times>=j/FPS)&(times<(j+1)/FPS)&(freq>0)]
        pitch.append(round(float(np.median(vals)),1) if len(vals)>=2 else None)
        window=a[max(0,round(t*SR)-400):round(t*SR)+400]
        level.append(round(float(10*np.log10(max(1e-12,np.mean(window**2)))),1))
    return pitch,level

def transcribe(model_path):
    from faster_whisper import WhisperModel
    model=WhisperModel(model_path,device='cpu',compute_type='int8',cpu_threads=4)
    segments,_=model.transcribe(str(MOVIE),word_timestamps=True,language='en',
                                temperature=0,beam_size=5)
    words=[[round(w.start,3),round(w.end,3),w.word.strip(),round(w.probability,3)]
           for seg in segments for w in seg.words]
    path=ROOT/'work/phase2-asr.json'
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(words,ensure_ascii=False),encoding='utf-8')
    return words

if __name__=='__main__':
    import argparse
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--transcribe',metavar='MODEL',help='base.en or an installed faster-whisper model directory')
    args=cli.parse_args()
    pitch,level=voice(pcm())
    f=face()
    voiced=[x for x in pitch if x]
    print('Voiced frames',len(voiced),'F0 percentiles',np.percentile(voiced,[5,25,50,75,95]),
          'level percentiles',np.percentile(level,[5,25,50,75,95]))
    for k in range(0,N,30):
        hz=[x for x in pitch[k:k+30] if x]
        print(k//30, len(hz),np.round(np.percentile(hz,[10,50,90]),1) if hz else None,
              round(np.mean(level[k:k+30]),1),np.round(f[k:k+30].mean(0)))
    if args.transcribe:
        print('Local word estimates',len(transcribe(args.transcribe)))

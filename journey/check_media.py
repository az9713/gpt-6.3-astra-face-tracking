"""Read-only supplementary audit. Run after verify.py with the exact local source."""
import subprocess
import cv2
import numpy as np

SOURCE="work/V8bwQmNM1Y8.mp4"
OUTPUTS=["output/bijan.mp4","output/tracked.mp4"]

def check_images():
    videos=[cv2.VideoCapture(n) for n in [SOURCE,*OUTPUTS]]
    videos[0].set(cv2.CAP_PROP_POS_FRAMES,642)
    errors=[]
    try:
        for i in range(900):
            a,b,c=[v.read()[1] for v in videos]
            f=cv2.imread(f"output/frames/frame_{i+1:04}.jpg")
            g=cv2.imread(f"output/face-frames/frame_{i+1:04}.jpg")
            assert f.shape==a.shape==(1080,1920,3) and g.shape==(384,384,3)
            crops=[f[768:980,1620:1830],g[72:284,84:294],b[768:980,1620:1830],c[158:370,124:334]]
            errors.append([cv2.absdiff(a[768:980,1620:1830],img).mean() for img in crops])
    finally:
        for v in videos:
            v.release()
    print("Full JPEG, crop JPEG, clean, tracked. Mean / peak / peak index")
    print(np.mean(errors,axis=0),np.max(errors,axis=0),np.argmax(errors,axis=0))
    assert np.max(errors)<8

def sound(name):
    command=["ffmpeg","-loglevel","error","-i",name,"-vn","-ac","1","-ar","16000","-f","f32le","-"]
    return np.frombuffer(subprocess.check_output(command),dtype="<f4")

def check_audio():
    src=sound(SOURCE)[342400:822400]
    for name in OUTPUTS:
        audio=sound(name)[:len(src)]
        correlation=np.corrcoef(audio,src)[0,1]
        lag=np.argmax(np.correlate(audio,src[1600:-1600],mode="valid"))-1600
        print(name,len(audio),correlation,"lag in samples",lag)
        assert len(audio)==480000 and correlation>.99 and lag==0

if __name__=="__main__":
    check_images()
    check_audio()

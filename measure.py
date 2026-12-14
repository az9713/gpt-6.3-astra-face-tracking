from pathlib import Path
import sys, time, csv
sys.path.insert(0,'work/lib')
import cv2, numpy as np
import mediapipe as mp
cv2.setNumThreads(1)
vis=mp.tasks.vision
def engine():
    return vis.FaceLandmarker.create_from_options(vis.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path='work/face_landmarker.task'),
        num_faces=1, min_face_detection_confidence=.42,min_face_presence_confidence=.48,
        output_face_blendshapes=True,output_facial_transformation_matrixes=True))

def measure(model,frame,box):
    x,y,r,b=box
    img=frame[y:b,x:r]
    h,w=img.shape[:2]
    if w>640:
        img=cv2.resize(img,(640,round(h*640/w)))
    result=model.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(img,cv2.COLOR_BGR2RGB)))
    if not result.face_landmarks: return None
    xy=np.array([(p.x*w+x,p.y*h+y) for p in result.face_landmarks[0]])
    a,c=xy.min(axis=0)
    d,e=xy.max(axis=0)
    rx,ry,rz=cv2.RQDecomp3x3(result.facial_transformation_matrixes[0][:3,:3].astype(float))[0]
    out=dict(x=(a+d)/2,y=(c+e)/2,w=d-a,h=e-c,pitch=rx,yaw=ry,roll=rz)
    out.update({p.category_name:p.score for p in result.face_blendshapes[0]})
    return out

def scan(source,dest,rate,regions):
    v=cv2.VideoCapture(source)
    fps=v.get(5)
    start=time.monotonic()
    total=round(v.get(7))
    print('Analyzing',fps,total,flush=True)
    i=k=good=0
    writer=None
    with engine() as model,open(dest,'w',newline='') as f:
        missing=[]
        while i<total:
            if i!=round(k*fps/rate):
                if not v.grab(): break
                i+=1
                continue
            ok,frame=v.read()
            if not ok: break
            record=dict(frame=i,t=i/fps)
            for box,accept in regions(i/fps):
                m=measure(model,frame,box)
                if m is not None and accept(m):
                    record.update(m)
                    good+=1
                    break
            if writer is None and 'x' in record:
                writer=csv.DictWriter(f,fieldnames=record.keys())
                writer.writeheader()
                writer.writerows(missing)
            if writer: writer.writerow({n:round(val,6) for n,val in record.items()})
            else: missing.append(record)
            if k%int(60*rate)==0:
                print(f'{i/fps:.1f}s of {total/fps:.1f}  {good}/{k+1}  elapsed {time.monotonic()-start:.1f}s',flush=True)
                f.flush()
            i+=1
            k+=1
    print('done',good,k,time.monotonic()-start,flush=True)

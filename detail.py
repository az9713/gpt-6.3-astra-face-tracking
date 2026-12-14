"""Re-measure the selected portion at the original 30 fps. Store projected landmarks and expression cues."""
from measure import engine, mp, cv2, np, sys, Path
from rank_windows import cues
import csv
def detail(start):
    output=Path('output')
    output.mkdir(exist_ok=True)
    v=cv2.VideoCapture('work/V8bwQmNM1Y8.mp4')
    v.set(1,start)
    mesh=[]
    levels=[]
    with engine() as model:
        for j in range(900):
            ok,frame=v.read()
            assert ok
            img=frame[645:,1510:]
            rgb=cv2.cvtColor(img,cv2.COLOR_BGR2RGB)
            res=model.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=rgb))
            if res.face_landmarks:
                xy=np.array([(p.x*410+1510,p.y*435+645) for p in res.face_landmarks[0]])
                if 72<np.ptp(xy[:,0])<260 and 1560<xy[:,0].mean()<1900:
                    mesh.append(xy)
                    levels.append(cues({a.category_name:a.score for a in res.face_blendshapes[0]}))
                    continue
            mesh.append(np.full((478,2),np.nan))
            levels.append(np.full(5,np.nan))
    v.release()
    mesh=np.array(mesh)
    levels=np.array(levels)
    valid=np.isfinite(levels[:,0])
    print('Frame coverage',valid.sum(),'of 900; missing',np.where(~valid)[0],flush=True)
    np.savez_compressed('work/detail_%d.npz'%start,xy=mesh.astype('f'),values=levels,start=start)
    with open(output/'cues.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['source_frame_0based','source_seconds','clip_seconds','detected','corner_lift','brow_lift','jaw_open','lid_closure','lip_rounding'])
        for i,row in enumerate(levels):
            w.writerow([start+i,round((start+i)/30,6),round(i/30,6),int(valid[i]),*[round(n,5) if np.isfinite(n) else '' for n in row]])
if __name__=='__main__': detail(int(sys.argv[1]))

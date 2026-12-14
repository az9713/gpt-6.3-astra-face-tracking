import cv2, numpy as np, sys
from pathlib import Path
cv2.setNumThreads(2)
def survey(id,cols,rows,w,offset):
    path=next(p for p in Path('work').glob(id+'.*') if p.suffix in ('.mp4','.mkv','.webm'))
    v=cv2.VideoCapture(str(path))
    fps=v.get(5)
    length=v.get(7)/fps
    h=round(v.get(4)*w/v.get(3))
    print(path,int(v.get(3)),int(v.get(4)),fps,v.get(7),length,flush=True)
    grid=np.zeros(((h+18)*rows,w*cols,3),np.uint8)
    i=0
    for n in range(cols*rows):
        k=round((n+.35)*length*fps/(cols*rows))
        while i<k:
            v.grab()
            i+=1
        ok,im=v.read()
        i+=1
        if not ok: break
        x=n%cols*w
        y=n//cols*(h+18)
        grid[y:y+h,x:x+w]=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
        t=offset+k/fps
        cv2.putText(grid,f'{int(t//60):02}:{int(t%60):02}  {k/fps:.1f}',(x+2,y+h+14),0,.44,(230,230,240),1,cv2.LINE_AA)
    cv2.imwrite('work/'+id+'.jpg',grid)
if __name__=='__main__':
    if 'ref' in sys.argv: survey('SRUtyfs-cD8',4,6,338,380)
    if 'source' in sys.argv: survey('V8bwQmNM1Y8',6,12,224,0)

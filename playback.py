"""Render synchronized expression signals and projected landmarks for the selected frames."""
import cv2,sys,numpy as np, subprocess as sp
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,'work/lib')
from mediapipe.tasks.python.vision.face_landmarker import FaceLandmarksConnections as F
from export import stamp
cv2.setNumThreads(1)
def color(s):
    return tuple(bytes.fromhex(s))
paper=color('0B1119')
white=color('F2F7FA')
grey=color('9EAFC0')
dull=color('263442')
mint=color('6FE4C8')
colors=[color(s) for s in ['FFBD62','63E1BF','FF8984','88B7FF','C6A0FF']]
names=['Corner lift','Brow lift','Jaw opening','Lid closure','Lip rounding']
def edges(tag):
    return np.array([(e.start,e.end) for e in getattr(F,'FACE_LANDMARKS_'+tag)])
web=edges('TESSELATION')
outlines=[(edges(k),c) for k,c in [('FACE_OVAL',grey),('NOSE',grey),('LEFT_EYE',colors[3]),('RIGHT_EYE',colors[3]),('LEFT_EYEBROW',colors[1]),('RIGHT_EYEBROW',colors[1]),('LIPS',colors[0])]]
fonts={}
def typeface(size,style):
    if (size,style) not in fonts:
        fonts[size,style]=ImageFont.truetype('C:/Windows/Fonts/'+{'b':'segoeuib','r':'segoeui','m':'consola'}[style]+'.ttf',size)
    return fonts[size,style]
def label(x,y,s,size=17,col=white,style='r',anchor='lm'):
    draw.text((x,y),s,fill=col,font=typeface(size,style),anchor=anchor)
def prepare(start):
    global draw
    data=np.load('work/detail_%s.npz'%start)
    xy=data['xy'].astype(float)
    raw=data['values']
    valid=np.isfinite(raw[:,0])
    # A 3-frame filter reduces single-frame jitter. Never display a face where detection failed.
    smooth=np.nansum([np.pad(raw,((1,0),(0,0)),mode='edge')[:-1],2*raw,np.pad(raw,((0,1),(0,0)),mode='edge')[1:]],axis=0)
    denominator=np.convolve(np.pad(valid.astype(float),1,mode='edge'),[1,2,1],mode='valid')
    smooth/=np.maximum(denominator[:,None],1)
    smooth[~valid]=np.nan
    lo,hi=np.nanpercentile(smooth,[2,98],axis=0)
    vals=np.clip((smooth-lo)/np.maximum(hi-lo,.05),0,1)
    bg=Image.new('RGB',(1280,720),paper)
    draw=ImageDraw.Draw(bg)
    label(42,40,'Bijan Bowen',31,white,'b')
    label(254,43,'/    Facial movement',23,grey)
    label(1235,40,'SOURCE     '+stamp(start)+'  –  '+stamp(start+900),18,mint,'m','rm')
    draw.line((42,78,1238,78),fill=dull)
    draw.ellipse((49,94,415,460),outline=dull,width=2)
    draw.ellipse((464,94,830,460),outline=dull,width=1)
    draw.ellipse((499,129,795,425),outline=(24,34,45))
    draw.line((647,94,647,460),fill=(24,34,45))
    draw.line((464,277,830,277),fill=(24,34,45))
    label(880,117,'RELATIVE MOVEMENT',16,grey,'b')
    for k,name in enumerate(names):
        y=165+55*k
        label(880,y,name,20,white,'b')
        draw.rounded_rectangle((880,y+19,1237,y+25),3,fill=dull)
    label(880,451,'Each scale follows its own range in this clip.',16,grey)
    draw.line((42,476,1238,476),fill=dull)
    ox,ex=222,1238
    for t in range(0,31,5):
        x=round(ox+(ex-ox)*t/30)
        draw.line((x,505,x,675),fill=dull)
        label(x,694,f'{t:02d}s',16,grey,'m','mm')
    label(42,694,'CLIP TIME',14,grey,'b')
    for k,name in enumerate(names):
        y=518+k*34
        label(42,y,name,17,colors[k],'b')
        draw.line((ox,y+12,ex,y+12),fill=dull)
    base=np.array(bg)
    xs=np.rint(np.arange(900)*(ex-ox)/900+ox).astype(int)
    ys=518+np.arange(5)*34+12-np.nan_to_num(vals)*24
    ys=np.rint(ys).astype(int)
    for k,col in enumerate(colors):
        for run in np.split(np.where(valid)[0],np.flatnonzero(np.diff(np.where(valid)[0])!=1)+1):
            if len(run)>1:
                cv2.polylines(base,[np.c_[xs[run],ys[run,k]].astype(np.int32)],False,col,1,cv2.LINE_AA)
    return base,xy,vals,valid,xs,ys
def render(start,preview):
    base,xy,vals,valid,xs,ys=prepare(start)
    src='work/V8bwQmNM1Y8.mp4'
    cap=cv2.VideoCapture(src)
    cap.set(1,start)
    if not preview:
        Path('output/face-frames').mkdir(parents=True,exist_ok=True)
        enc=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1280x720','-framerate','30','-i','pipe:0','-ss',str(start/30),'-t','30','-i',src,'-map','0:v:0','-map','1:a:0','-c:v','libx264','-threads','4','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-t','30','-movflags','+faststart','output/tracked.mp4'],stdin=sp.PIPE)
    mask=np.zeros((356,356),np.uint8)
    cv2.circle(mask,(178,178),177,255,-1,cv2.LINE_AA)
    for i in range(900):
        ok,im=cap.read()
        assert ok
        if preview and i not in (15,310,590):continue
        if not preview:
            assert cv2.imwrite(f'output/face-frames/frame_{i+1:04d}.jpg',im[696:,1536:],[cv2.IMWRITE_JPEG_QUALITY,96])
        canvas=base.copy()
        crop=cv2.cvtColor(im[709:1065,1550:1906],cv2.COLOR_BGR2RGB)
        cv2.copyTo(crop,mask,canvas[99:455,54:410])
        if valid[i]:
            coords=xy[i]
            center=(coords.max(0)+coords.min(0))/2
            pts=np.int32(np.rint((coords-center)*min(1.70,297/np.ptp(coords[:,1]))+[647,277]))
            cv2.polylines(canvas,pts[web],False,(36,69,78),1,cv2.LINE_AA)
            for p in pts:cv2.circle(canvas,p,1,(93,160,165),-1,cv2.LINE_AA)
            for indices,col in outlines:
                cv2.polylines(canvas,pts[indices],False,col,1 if col==grey else 2,cv2.LINE_AA)
            for k,c in enumerate(colors):
                y=165+55*k
                length=int(vals[i,k]*356)
                if length>0:cv2.rectangle(canvas,(880,y+19),(880+length,y+25),c,-1)
                s=f'{vals[i,k]*100:3.0f}'
                cv2.putText(canvas,s,(1189,y+6),cv2.FONT_HERSHEY_DUPLEX,.63,c,1,cv2.LINE_AA)
        else:
            cv2.putText(canvas,'No detection',(567,280),0,.67,grey,1,cv2.LINE_AA)
        x=int(xs[i])
        cv2.line(canvas,(x,499),(x,674),white,1,cv2.LINE_AA)
        for k,c in enumerate(colors):
            if valid[i]:
                cv2.circle(canvas,(x,int(ys[i,k])),5,paper,-1,cv2.LINE_AA)
                cv2.circle(canvas,(x,int(ys[i,k])),3,c,-1,cv2.LINE_AA)
        cv2.putText(canvas,stamp(start+i),(42,500),cv2.FONT_HERSHEY_DUPLEX,.49,white,1,cv2.LINE_AA)
        if preview:cv2.imwrite('work/test%d.jpg'%i,cv2.cvtColor(canvas,cv2.COLOR_RGB2BGR))
        else:enc.stdin.write(canvas.tobytes())
    if not preview:
        enc.stdin.close()
        assert enc.wait()==0
    cap.release()
if __name__=='__main__': render(int(sys.argv[1]),'--preview' in sys.argv)

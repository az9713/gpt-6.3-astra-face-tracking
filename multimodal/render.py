"""Stack the original visualization and time-locked voice and phrase evidence."""
import json, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from signals import MOVIE, HERE, N, verify_source

verify_source()
data=json.loads((HERE/'analysis.json').read_text(encoding='utf8'))
OUT=MOVIE.with_name("multimodal.mp4")
ink='#F2F7FA'
mint='#6FE4C8'
violet='#C6A0FF'
gold='#FFBD62'
muted='#A6B7C8'
line='#2B4050'

def font(size,bold=False):
    for path in ('segoeuib.ttf' if bold else 'segoeui.ttf',
                 'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'):
        try:return ImageFont.truetype(path,size)
        except OSError:pass
    raise OSError("Install Segoe UI or DejaVu Sans for the text overlay.")

ft={k:font(*v) for k,v in {'key':(15,True),'label':(35,True),'main':(21,True),'sub':(19,False),'num':(16,True)}.items()}
def label(x,y,text,style,color,max_width):
    face=ft[style]
    if draw.textlength(text,font=face)>max_width:
        face=font(17)
    if draw.textlength(text,font=face)>max_width:
        raise ValueError('Caption does not fit: '+text)
    draw.text((x,y),text,fill=color,font=face,anchor='lm')

# Same x-axis as the five traces immediately above. Break pitch at every unvoiced frame.
base=Image.new("RGB",(1280,280),"#101C29")
draw=ImageDraw.Draw(base)
draw.line((0,0,1280,0),fill=line,width=2)
draw.line((42,112,1238,112),fill=line)
for n in range(7):
    x=round(222+n*1016/6)
    draw.line((x,10,x,99),fill=line)
paths=[]
for k,(name,series,lo,hi,color) in enumerate([('Pitch',data['pitch'],75,360,mint),
                                               ('Level',data['level'],-60,0,violet)]):
    y=51+45*k
    label(42,y-19,name,'num',color,70)
    draw.line((222,y,1238,y),fill=line)
    pts=[]
    for i,value in enumerate(series):
        point=None if value is None else (round(222+1016*i/N),round(y-39*min(1,max(0,(value-lo)/(hi-lo)))))
        if point:
            if pts and pts[-1]:draw.line((pts[-1],point),fill=color,width=2)
            else:draw.point(point,fill=color)
        pts.append(point)
    paths.append(pts)

cmd=['ffmpeg','-y','-loglevel','error','-i',str(MOVIE),'-f','rawvideo','-pixel_format','rgb24',
    '-video_size','1280x280','-framerate','30','-i','pipe:0','-filter_complex',
    '[0:v][1:v]vstack=inputs=2:shortest=1[v]','-map','[v]','-map','0:a','-c:v','libx264',
    '-threads','4','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-c:a','copy',
    '-movflags','+faststart',str(OUT)]
enc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
count=0
try:
    for item in data['phrases']:
        a,b=item['start'],item['end']
        assert a==count and b>a
        panel=base.copy()
        draw=ImageDraw.Draw(panel)
        draw.line((329,132,329,255),fill=line)
        label(42,141,'POSSIBLE READING','key',muted,270)
        label(41,180,item['readings'][-1],'label',gold,275)
        label(42,220,'Face + voice + words','sub',ink,270)
        label(42,248,'Interpretation only','key',muted,270)
        label(361,144,'FACE','key',mint,98)
        label(361,188,'VOICE','key',violet,98)
        label(361,232,'CONTEXT','key',gold,98)
        label(461,144,item['visible'],'main',ink,775)
        voice=f"{item['delivery']}    /    {item['pace']:.1f} words per second    /    {item['voiced']} of {b-a} frames voiced"
        label(461,188,voice,'sub',ink,775)
        label(461,232,item['context'],'sub',ink,775)
        for i in range(a,b):
            frame=panel.copy()
            draw=ImageDraw.Draw(frame)
            hz=data['pitch'][i]
            label(105,32,f'{hz:.0f} Hz' if hz else '—','num',ink,110)
            label(105,77,f"{data['level'][i]:.0f} dBFS",'num',ink,110)
            x=round(222+1016*i/N)
            draw.line((x,9,x,100),fill=ink)
            for trace,col in zip(paths,[mint,violet]):
                if trace[i]:
                    _,y=trace[i]
                    draw.ellipse((x-4,y-4,x+4,y+4),fill=col,outline=ink)
            enc.stdin.write(frame.tobytes())
            count+=1
finally:
    enc.stdin.close()
    status=enc.wait()
if status!=0 or count!=N: raise RuntimeError((status,count))
print('Rendered',count,'frames,',OUT.stat().st_size,'bytes')

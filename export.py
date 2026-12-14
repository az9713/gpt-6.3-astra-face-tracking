"""Extract one contiguous 30 s window from the 1080p30 Bijan source."""
import argparse
import csv
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SOURCE = Path('work/V8bwQmNM1Y8.mp4')
OUT = Path('output')
FPS = 30
COUNT = 30 * FPS


def stamp(i):
    ms = round(i * 1000 / FPS)
    return f'{ms//60000:02}:{ms//1000%60:02}.{ms%1000:03}'


def font(size, bold=False):
    try:
        return ImageFont.truetype('segoeuib.ttf' if bold else 'segoeui.ttf', size)
    except OSError:
        return ImageFont.load_default(size=size)


def crop(img, face, side):
    x, y, w, h = face
    size = min(img.width, img.height, round(max(w, h) * 1.55))
    x = max(0, min(img.width - size, round(x - size / 2)))
    y = max(0, min(img.height - size, round(y - size * .55)))
    return img.crop((x, y, x+size, y+size)).resize((side, side), Image.Resampling.LANCZOS)


def preview(start, faces):
    import cv2
    v = cv2.VideoCapture(str(SOURCE))
    v.set(1, start)
    sheet = Image.new('RGB', (1320, 6*151), '#121618')
    d = ImageDraw.Draw(sheet)
    for k in range(COUNT):
        if not v.grab():
            raise ValueError('Source ended')
        if k % 15:
            continue
        _, frame = v.retrieve()
        img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        x, y = k//15%10*132, k//150*151
        sheet.paste(crop(img, faces(start+k), 130), (x,y))
        d.text((x+2,y+130), f'{k/30:.1f} s', font=font(14))
    v.release()
    sheet.save(f'work/look_{start}.jpg', quality=92)


def export(start):
    frames = OUT/'frames'
    frames.mkdir(parents=True, exist_ok=True)
    subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-ss',f'{start/FPS:.6f}',
                    '-t','30','-i',str(SOURCE),'-map','0:v','-map','0:a:0',
                    '-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',
                    '-c:a','aac','-b:a','192k','-movflags','+faststart',str(OUT/'bijan.mp4'),
                    '-map','0:v','-fps_mode','passthrough','-q:v','2',str(frames/'frame_%04d.jpg')],
                   check=True)
    assert len(list(frames.glob('frame_*.jpg'))) == COUNT
    with (OUT/'index.csv').open('w',newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['file','source_frame_0based','source_time','source_seconds','clip_seconds'])
        for k in range(COUNT):
            path = frames/f'frame_{k+1:04d}.jpg'
            with Image.open(path) as img:
                assert img.size == (1920,1080)
                img.verify()
            writer.writerow([path.relative_to(OUT).as_posix(),start+k,stamp(start+k),
                             f'{(start+k)/FPS:.6f}',f'{k/FPS:.6f}'])


def contact(start, faces, picks):
    assert len(picks) == 12 and all(0<=k<COUNT for k,_ in picks)
    sheet = Image.new('RGB',(1312,1210),'#101518')
    d = ImageDraw.Draw(sheet)
    d.text((32,19),'Bijan   /   30 seconds of facial movement',font=font(33,True))
    d.text((32,69),f'{stamp(start)}  –  {stamp(start+COUNT)}     /     Source timestamps     /     12 of 900 frames',font=font(20),fill='#9ce8cd')
    for j, (k,label) in enumerate(picks):
        x,y = 32+316*(j%4), 120+360*(j//4)
        with Image.open(OUT/'frames'/f'frame_{k+1:04d}.jpg') as img:
            sheet.paste(crop(img,faces(start+k),300),(x,y))
        d.text((x,y+304),stamp(start+k),font=font(18,True),fill='#9ce8cd')
        d.text((x+112,y+304),label,font=font(18))
    sheet.save(OUT/'expressions.jpg',quality=95,subsampling=0)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('track',type=Path)
    p.add_argument('start',type=int,nargs='+',help='First source frame (zero-based)')
    p.add_argument('--preview',action='store_true')
    p.add_argument('--sheet-only',action='store_true')
    p.add_argument('--picks',type=Path,help='12 lines of frame offset and label, separated by a space')
    args=p.parse_args()
    with args.track.open() as f:
        boxes={int(row['frame']):tuple(float(row[l]) for l in 'xywh')
               for row in csv.DictReader(f) if row['x']}
    def nearest(i):
        return boxes[min(boxes,key=lambda k:abs(k-i))]
    if args.preview:
        for start in args.start:
            preview(start, nearest)
    else:
        start, = args.start
        if not args.sheet_only:
            export(start)
        if args.picks:
            picks=[(int(i),label) for i,label in (s.split(' ',1) for s in args.picks.read_text().splitlines())]
            contact(start, nearest, picks)

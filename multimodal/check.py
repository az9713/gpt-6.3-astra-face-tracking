"""Regression test for the published example. Run from the repository root."""
import json
import re
import subprocess
from signals import ROOT, HERE, MOVIE, FPS, N
from analyze import build

def run(*args):
    return subprocess.check_output(args, text=True).strip()

def audio(path):
    return run('ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-c:a','copy',
               '-f','hash','-hash','sha256','-')

def check():
    data=json.loads((HERE/'analysis.json').read_text(encoding='utf8'))
    html=(ROOT/'DEVELOPMENT-JOURNEY.html').read_text(encoding='utf8')
    assert data==json.loads(re.search(r'const data=(\{.*?\});\n',html)[1])
    assert data==build(data['wordTimes']), 'Recomputed analysis differs'
    assert data['frames']==len(data['pitch'])==len(data['level'])==N
    assert sum(v is not None for v in data['pitch'])==582 and data['median']==160.4
    assert len(data['wordTimes'])==110
    rows=data['phrases']
    assert len(rows)==17 and sum(p['words'] for p in rows)==110
    assert [i for p in rows for i in range(p['start'],p['end'])]==list(range(N))
    assert sum(p['voiced'] for p in rows)==582
    assert sum(p['readings'][2]=='Unclear' for p in rows)==5
    assert [sum(p['readings'][i]!=p['readings'][j] for p in rows)
            for i,j in [(0,1),(1,2),(0,2)]]==[8,12,11]
    assert [sum(p['early'][i]==p['readings'][i]==p['late'][i] for p in rows)
            for i in range(3)]==[16,14,17]
    assert rows[15]['readings']==['Surprised','Surprised','Emphatic']
    assert rows[15]['voiced']==15 and rows[15]['hz']==225.2
    assert data['pitch'][831]==232.5
    out=MOVIE.with_name('multimodal.mp4')
    assert audio(MOVIE)==audio(out)
    for path,height in [(MOVIE,720),(out,1000)]:
        streams=json.loads(run('ffprobe','-v','error','-count_frames','-show_streams',
                               '-of','json',str(path)))['streams']
        v,a=streams
        assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p'
        assert (v['width'],v['height'])==(1280,height)
        assert v['avg_frame_rate']==f'{FPS}/1' and int(v['nb_read_frames'])==N
        assert a['codec_name']=='aac' and a['channels']==2
        assert all(float(s['start_time'])==0 and float(s['duration'])==30 for s in streams)
    # Compare the original to the top of the new encode, including every frame.
    result=subprocess.run(['ffmpeg','-nostats','-i',str(MOVIE),'-i',str(out),'-filter_complex',
        '[1:v]crop=1280:720:0:0[top];[0:v][top]psnr','-an','-f','null','-'],
        capture_output=True,text=True,check=True)
    psnr=re.search(r'average:([\d.]+) min:([\d.]+)',result.stderr)
    print('Top 720 rows, average and minimum frame PSNR in dB',psnr.groups())
    assert float(psnr[1])>35 and float(psnr[2])>30
    print('PASS. Analysis, reader, timing, stereo AAC payload and video alignment.')

if __name__=='__main__':
    check()

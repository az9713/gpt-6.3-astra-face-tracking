"""Combine measured cues with reviewed speech acts. Reproducible case study, not a trained classifier."""
import argparse, json
import numpy as np
from signals import HERE, ROOT, FPS, N, face, voice, pcm

# First frame, reviewed speech act, observable detail, paraphrased language context, interpretation limit.
# Review was performed on the whole recorded utterance. Speech acts are input annotations.
PHRASES = [
 (0,'occlusion','A hand crosses one brow.','He introduces a collection of game demos.','The hand makes the brow peak unreliable.'),
 (31,'setup','Brows settle as his gaze shifts.','He signals a candid assessment.','Looking down may simply mean reading.'),
 (89,'setup','The brow stays low through a small smile.','He describes his expectations before this model.','A change of tone can introduce a quotation.'),
 (157,'objection','The mouth corners rise under a low brow.','He acts out an objection he once might have made.','The skepticism belongs to the imagined speaker.'),
 (199,'objection','The smile recedes and the brow stays low.','He imagines someone alleging reused game assets.','This is still part of the hypothetical accusation.'),
 (260,'punchline','The smile broadens as his brows lift.','He finishes the accusation about online attention.','The grin may be part of the performance.'),
 (301,'pivot','The smile holds through a marked pause.','He shifts from an imagined critic to his own story.','Pitch here comes from a short voiced burst.'),
 (345,'recount','His brows pull inward as the smile fades.','He describes being on the receiving end.','A personal anecdote alone cannot establish distress.'),
 (391,'correction','One eye narrows and the mouth corners lift.','He immediately softens his own choice of words.','The squint could reflect emphasis or a blink.'),
 (425,'explanation','A smile gives way to a downward glance.','He describes posting a game demonstration.','The smile overlaps a change of subject.'),
 (495,'duration','Both brows rise while the eyes open wider.','He stresses that the build took 26 minutes.','A striking number can invite emphasis without surprise.'),
 (547,'explanation','The brows lower during steady narration.','He points back to an earlier model test.','A steady gaze says little about private feelings.'),
 (624,'technical','Open eyes accompany rounded lips.','He describes more intricate technical tests.','Speech articulation can explain the lip shape.'),
 (691,'recommendation','His eyes stay open with little corner lift.','He directs viewers to the more technical video.','A brisk recommendation can look intent.'),
 (768,'aside','His mouth rounds and the smile drops.','He adds that viewers might watch both videos.','The wording suggests a joke, but the face is quiet.'),
 (805,'restart','The brows rise sharply after a gap in speech.','He starts to describe the audience response, then restarts.','A high restart can resemble a reaction to unexpected news.'),
 (858,'cutoff','The brows settle as the jaw keeps moving.','The next thought begins just before the cut.','The end of the sentence is outside the clip.'),
]

def read_face(avg,peak):
    smile,brow,jaw,lids,rounding=avg
    if brow>=60 and peak[2]>=60: return 'Surprised'
    if lids>=60 and smile>=40: return 'Skeptical'
    if smile>=45: return 'Amused'
    if peak[1]>=80 and lids<25: return 'Surprised'
    if smile<15: return 'Neutral'
    if brow<=25 or lids<=25: return 'Focused'
    return 'Unclear'

def interpret(phrase,avg,peak,hz,baseline,db,coverage,pace):
    face_only=read_face(avg,peak)
    shift=12*np.log2(hz/baseline) if hz else None
    smile,brow,jaw,lids,rounding=avg
    # A high F0 during only a brief voiced portion must be qualified.
    if coverage<.2 or hz is None:
        tone='Too little voice'
    elif shift>=3:
        tone='High pitch burst' if coverage<.5 else 'Elevated pitch'
    elif shift<=-1 and db<=-18:
        tone='Lower and softer'
    elif pace>=4.5:
        tone='Brisk speech'
    elif abs(shift)<1.5:
        tone='Midrange pitch'
    else:
        tone='Higher pitch' if shift>0 else 'Lower pitch'
    vocal=face_only
    if coverage<.2 or hz is None:
        vocal='Unclear'
    elif face_only=='Surprised' and shift<2:
        vocal='Emphatic' if pace>=3 else 'Unclear'
    elif smile>=60 and shift>=3:
        vocal='Animated'
    elif face_only=='Neutral' and shift<=-1 and db<=-18:
        vocal='Subdued'
    elif brow<=25 and shift<=-1 and smile>25:
        vocal='Skeptical'
    elif lids<25 and pace>=4.5:
        vocal='Focused'
    # These are explicit editorial rules for this particular performance.
    joint=vocal
    if phrase in {'occlusion','cutoff','technical'} or hz is None or coverage<.2:
        joint='Unclear'
    elif phrase=='objection' and brow<25 and shift<0:
        joint='Skeptical'
    elif phrase in {'punchline','pivot'} and smile>=45:
        joint='Amused'
    elif phrase=='correction' and lids>=60 and smile>=40:
        joint='Wry'
    elif phrase=='duration' and peak[1]>=80 and lids<30:
        joint='Emphatic'
    elif phrase=='restart' and brow>60 and shift>=3:
        joint='Emphatic'
    elif phrase=='recommendation' and pace>=4.5 and lids<25:
        joint='Focused'
    elif phrase=='aside' and smile<15:
        joint='Neutral'
    elif phrase in {'setup','explanation'}:
        joint='Focused' if brow<25 else 'Unclear'
    elif phrase=='recount':
        joint='Unclear'
    return [face_only,vocal,joint],tone

def passages(word_times,f,pitch,level,base,offset=0):
    phrases=[]
    for j,(start,act,visible,context,limit) in enumerate(PHRASES):
        start=start+offset if j else 0
        end=PHRASES[j+1][0]+offset if j+1<len(PHRASES) else N
        hz=[x for x in pitch[start:end] if x]
        med=float(np.median(hz)) if hz else None
        db=float(np.median(level[start:end]))
        coverage=len(hz)/(end-start)
        words=sum(start<=(a+b)*FPS/2<end for a,b in word_times)
        pace=words*FPS/(end-start)
        window=f[start:end]
        avg=window.mean(0)
        peak=window.max(0)
        readings,delivery=interpret(act,avg,peak,med,base,db,coverage,pace)
        row=dict(start=start,end=end,act=act,visible=visible,context=context,limit=limit,
                 hz=round(med,1) if med else None,db=round(db,1),voiced=len(hz),
                 semitones=round(float(12*np.log2(med/base)),1) if med else None,
                 words=words,pace=round(pace,2),delivery=delivery,readings=readings,
                 mean=avg.round(1).tolist(),peak=peak.tolist())
        phrases.append(row)
    assert sum(r['words'] for r in phrases)==len(word_times)
    return phrases

def build(word_times):
    f=face()
    pitch,level=voice(pcm())
    base=float(np.median([x for x in pitch if x]))
    args=word_times,f,pitch,level,base
    phrases=passages(*args)
    early,late=(passages(*args,offset=d) for d in (-3,3))
    for row,a,b in zip(phrases,early,late):
        row['early']=a['readings']
        row['late']=b['readings']
        print(row['start'],row['act'],*row['readings'],' / shifted',row['early'][-1],row['late'][-1])
    return dict(median=base,frames=N,fps=FPS,sourceStart=642,pitch=pitch,level=level,
                phrases=phrases,wordTimes=word_times)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fresh',action='store_true',help='Read local ASR timing and export start/end pairs only.')
    args=parser.parse_args()
    dest=HERE/'analysis.json'
    if args.fresh:
        words=[w[:2] for w in json.loads((ROOT/'work/phase2-asr.json').read_text(encoding='utf8'))]
    else:
        words=json.loads(dest.read_text(encoding='utf8'))['wordTimes']
    result=build(words)
    dest.write_text(json.dumps(result,ensure_ascii=False,allow_nan=False,indent=1)+'\n',encoding='utf8')

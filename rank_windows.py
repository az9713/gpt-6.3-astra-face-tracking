"""Rank 30-second windows in the 5 Hz host track, one start every six source frames."""
import numpy as np, csv
from numpy.lib.stride_tricks import sliding_window_view
def cues(data):
    def pair(name):
        return (data[name+'Left']+data[name+'Right'])/2
    return np.stack([pair('mouthSmile'),data['browInnerUp']*.5+pair('browOuterUp')*.5-pair('browDown')*.45,
                     data['jawOpen'],pair('eyeBlink')+.35*pair('eyeSquint')-.5*pair('eyeWide'),
                     .65*data['mouthPucker']+.35*data['mouthFunnel']],axis=-1)
def rank():
    track=np.genfromtxt('work/track.csv',delimiter=',',names=True)
    valid=((track['x']>1560)&(track['x']<1900)&(track['y']>705)&(track['y']<1035)
        &(track['w']<260)&(track['w']>72)&(abs(track['yaw'])<57)&(abs(track['pitch'])<50))
    print('Last sample, valid, total:',track['t'][-1],valid.sum(),len(track))
    signals=cues(track)
    norm=np.maximum(.15,np.ptp(np.percentile(signals[valid],[2,98],axis=0),axis=0))
    print('2-98 range',norm)
    scaled=signals/norm
    scaled[~valid]=np.nan
    n=150
    coverage=sliding_window_view(valid,n).mean(1)
    # Exclude incomplete windows and any clip with a continuous half second dropout.
    eligible=(coverage>=.98)&(sliding_window_view(sliding_window_view(valid,3).any(1),n-2).all(1))
    eligible &= (track['frame'][:len(eligible)]+900<=59587)
    windows=sliding_window_view(scaled,n,axis=0)[eligible]
    span=np.diff(np.nanpercentile(windows,[5,95],axis=2),axis=0)[0]
    velocity=np.nanmean(np.minimum(np.abs(np.diff(windows,axis=2)),1),axis=2)
    weight=np.array([.30,.23,.18,.17,.12])
    # Balance change over the entire interval with change from sample to sample.
    # Floors keep nearly static cues (especially lip rounding) from magnifying noise.
    def relative(m,floor):
        return m/np.maximum(floor,np.median(m,axis=0))
    ranges=relative(span,.35)@weight
    motion=relative(velocity,.07)@weight
    score=(.55*ranges+.45*motion)*coverage[eligible]
    starts=track['frame'][:len(eligible)][eligible].astype(int)
    inds=np.argsort(-score)
    chosen=[]
    with open('work/ranked.csv','w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['start_frame','start_seconds','score','range_index','motion_index','coverage','smile_span','brows_span','jaw_span','lids_span','rounding_span'])
        for j in inds:
            s=starts[j]
            row=[s,s/30,score[j],ranges[j],motion[j],coverage[s//6],*(span[j]*norm)]
            writer.writerow([round(float(x),6) for x in row])
            if len(chosen)<10 and all(abs(s-p)>=900 for p in chosen):
                print(s,f'{s/30:.2f}',np.round(row[2:],3))
                chosen.append(s)
    print('eligible',len(inds),'all starts',len(eligible),flush=True)
    return chosen

if __name__=='__main__':rank()

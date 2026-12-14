"""Read-only independent check. Run from the repository root after a local build."""
from pathlib import Path
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as slide

def audit():
    t=np.genfromtxt("work/track.csv", names=True, delimiter=",")
    rows=np.genfromtxt("work/ranked.csv", names=True, delimiter=",")
    np.testing.assert_array_equal(t["frame"],np.arange(0,59587,6))
    def avg(k): return (t[k+"Left"] + t[k+"Right"])/2
    raw=np.column_stack([avg("mouthSmile"),.5*(t["browInnerUp"]+avg("browOuterUp"))-.45*avg("browDown"),
        t["jawOpen"],avg("eyeBlink")+.35*avg("eyeSquint")-.5*avg("eyeWide"),
        .65*t["mouthPucker"]+.35*t["mouthFunnel"]])
    ok=(abs(t["x"]-1730)<170)&(abs(t["y"]-870)<165)&(abs(t["w"]-166)<94)&(abs(t["yaw"])<57)&(abs(t["pitch"])<50)
    valid=slide(ok,150)[:9782]
    covered=valid.sum(1)>=147
    complete=~((~valid[:,:-2])&(~valid[:,1:-1])&(~valid[:,2:])).any(1)
    keep=covered&complete
    ids=np.flatnonzero(keep)
    print("samples / detected / usable",len(t),np.isfinite(t["x"]).sum(),ok.sum())
    print("duration / coverage / no triple dropout",len(valid),covered.sum(),len(ids))
    span=np.ptp(np.percentile(raw[ok],[2,98],axis=0),axis=0)
    unit=span.clip(.15)
    raw[~ok]=np.nan
    windows=slide(raw,150,axis=0)[ids]
    spread=np.nanpercentile(windows,95,axis=2)-np.nanpercentile(windows,5,axis=2)
    R=spread/unit
    M=np.nanmean((np.abs(np.diff(windows,axis=2))/unit[None,:,None]).clip(max=1),axis=2)
    wt=np.array([.30,.23,.18,.17,.12])
    v=valid[ids].mean(1)
    r=R/np.median(R,axis=0).clip(.35)
    m=M/np.median(M,axis=0).clip(.07)
    contribution=(.55*r+.45*m)*wt*v[:,None]
    score=contribution.sum(1)
    order=np.argsort(-score)
    np.testing.assert_array_equal(rows["start_frame"],6*ids[order])
    np.testing.assert_allclose(rows["score"],score[order],atol=5.01e-7,rtol=0)
    best=order[0]
    print("norm before floor",span,"medians",np.median(R,axis=0),np.median(M,axis=0))
    print("best",ids[best]*6,score[best],"coverage",v[best])
    print("columns: raw spread, R, M, relative R, relative M, contribution")
    print(np.column_stack([a[best] for a in (spread,R,M,r,m,contribution)]))
    print("winner if one cue is removed, in seconds",ids[np.argmax(score[:,None]-contribution,axis=0)]/5)
    for alpha in [0,.3,.4,.45,.5,.55,.6,.65,.7,1]:
        print("range weight",alpha,"start",ids[np.argmax(v*((alpha*r+(1-alpha)*m)@wt))]/5)
    data=np.load("work/detail_642.npz")
    xy=data["xy"].astype(float)
    z=data["values"]
    assert xy.shape==(900,478,2) and z.shape==(900,5) and np.isfinite(z).all()
    coarse=raw[107:257]
    print("largest difference, shared samples",np.abs(coarse-z[::6]).max(axis=0))
    pad=np.pad(z,((1,1),(0,0)),mode="edge")
    filtered=(pad[:-2]+2*pad[1:-1]+pad[2:])/4
    low,high=np.percentile(filtered,[2,98],axis=0)
    shown=np.clip((filtered-low)/np.maximum(.05,high-low),0,1)
    print("display low, high",low,high)
    for i in [12,315,318,375,405,450,856]:
        print("offset",i,"raw",z[i],"shown",np.round(shown[i]*100))
    j=318
    print("raw neighbors",z[j-1:j+2,0],"smoothed",filtered[j,0],"scaled",shown[j,0])
    print("coarse left/right",t["mouthSmileLeft"][160],t["mouthSmileRight"][160])
    center=(xy[j].min(0)+xy[j].max(0))/2
    scale=min(1.70,297/np.ptp(xy[j,:,1]))
    print("landmark 1",xy[j,1],(xy[j,1]-[1510,645])/[410,435],center,scale,
          np.rint((xy[j,1]-center)*scale+[647,277]))
    print("PASS. All scores match to CSV precision.")
    return rows,shown

if __name__=="__main__":
    audit()

"""TUM fr1_xyz metric RGB-D visual odometry pilot; no loop closure."""
import argparse
import bisect
import hashlib
import json
from pathlib import Path, PurePosixPath
import tarfile
import cv2
import numpy as np
from scipy.spatial.transform import Rotation, Slerp

K = np.array([[525.,0.,319.5],[0.,525.,239.5],[0.,0.,1.]])
ROOT = 'rgbd_dataset_freiburg1_xyz'


def listing(text, width):
    rows=[]
    for line in text.splitlines():
        a=line.split('#',1)[0].split()
        if not a: continue
        if len(a)!=width: raise ValueError('Bad index width')
        t=float(a[0])
        if not np.isfinite(t) or (rows and t<=rows[-1][0]): raise ValueError('Nonmonotonic index')
        rows.append((t,a[1:]))
    if len(rows)<2: raise ValueError('Short index')
    return rows


def pair(rgb, depth, tolerance=.020):
    """Monotonic one-to-one nearest matching; no depth reuse."""
    ts=[t for t,_ in depth]; last=-1; out=[]
    for t,p in rgb:
        i=bisect.bisect_left(ts,t,lo=last+1)
        candidates=[j for j in (i-1,i) if last<j<len(ts)]
        if candidates:
            j=min(candidates,key=lambda j:(abs(ts[j]-t),j))
            if abs(ts[j]-t)<=tolerance:
                out.append((t,p[0],ts[j],depth[j][1][0]));last=j
    return out


def pose(R,t):
    T=np.eye(4);T[:3,:3]=R;T[:3,3]=np.asarray(t).reshape(3);return T


def relative_pnp(xyz, uv):
    xyz=np.asarray(xyz,np.float64);uv=np.asarray(uv,np.float64)
    if xyz.ndim!=2 or xyz.shape[1]!=3 or uv.shape!=(len(xyz),2) or len(xyz)<20 or not np.isfinite(xyz).all() or not np.isfinite(uv).all() or np.any(xyz[:,2]<=0): raise ValueError('Insufficient/invalid correspondences')
    ok,r,t,idx=cv2.solvePnPRansac(xyz,uv,K,None,iterationsCount=200,reprojectionError=2.5,confidence=.999,flags=cv2.SOLVEPNP_EPNP)
    if not ok or idx is None or len(idx)<15 or len(idx)/len(xyz)<.35: raise ValueError('PnP inlier gate failed')
    ix=idx.ravel();r,t=cv2.solvePnPRefineLM(xyz[ix],uv[ix],K,None,r,t)
    R=cv2.Rodrigues(r)[0]; transformed=xyz[ix]@R.T+t.reshape(3)
    if not np.isfinite(transformed).all() or np.any(transformed[:,2]<=0): raise ValueError('Invalid PnP solution')
    projected,_=cv2.projectPoints(xyz[ix],r,t,K,None)
    rmse=float(np.sqrt(np.mean(np.sum((projected.reshape(-1,2)-uv[ix])**2,axis=1))))
    if not np.isfinite(rmse) or rmse>2.5: raise ValueError('Reprojection gate failed')
    return pose(R,t),len(ix),rmse


def estimate(a,da,b):
    orb=cv2.ORB_create(nfeatures=2000)
    ka,fa=orb.detectAndCompute(a,None);kb,fb=orb.detectAndCompute(b,None)
    if fa is None or fb is None or len(fa)<2 or len(fb)<2: raise ValueError('Missing ORB descriptors')
    bf=cv2.BFMatcher(cv2.NORM_HAMMING)
    def good(x,y):
        return {m.queryIdx:m.trainIdx for row in bf.knnMatch(x,y,k=2) if len(row)==2 for m,n in [row] if m.distance<.8*n.distance}
    forward,back=good(fa,fb),good(fb,fa);xyz=[];uv=[]
    for i,j in forward.items():
        if back.get(j)!=i:continue
        u,v=ka[i].pt;ui,vi=int(round(u)),int(round(v))
        if not(0<=ui<640 and 0<=vi<480):continue
        z=float(da[vi,ui])/5000
        if not .2<=z<=8:continue
        xyz.append([(u-K[0,2])*z/K[0,0],(v-K[1,2])*z/K[1,1],z]);uv.append(kb[j].pt)
    return relative_pnp(xyz,uv)


def reference(rows, times):
    ts=np.array([t for t,_ in rows]);v=np.array([a for _,a in rows],float)
    if not np.isfinite(v).all() or np.any(np.abs(np.linalg.norm(v[:,3:],axis=1)-1)>.01): raise ValueError('Bad reference poses')
    rot=Slerp(ts,Rotation.from_quat(v[:,3:]));result=[]
    for t in times:
        j=int(np.searchsorted(ts,t));
        if j==0 or j==len(ts) or ts[j]-ts[j-1]>.05:result.append(None);continue
        pos=np.array([np.interp(t,ts,v[:,k]) for k in range(3)])
        result.append(pose(rot([t]).as_matrix()[0],pos))
    return result


def evaluate(est, ref):
    matched=[i for i,t in enumerate(ref) if t is not None]
    if len(matched)<2:return dict(matched=len(matched),ate_rmse_m=None,rpe_translation_rmse_m=None,rpe_rotation_rmse_deg=None,rpe_pairs=0)
    k=matched[0];align=ref[k]@np.linalg.inv(est[k]);e=[align@t for t in est]
    ate=[np.linalg.norm(e[i][:3,3]-ref[i][:3,3]) for i in matched]
    pairs=[]
    for i,j in zip(matched,matched[1:]):
        if j!=i+1:continue
        d=np.linalg.inv(np.linalg.inv(ref[i])@ref[j])@(np.linalg.inv(e[i])@e[j]);pairs.append((np.linalg.norm(d[:3,3]),np.degrees(Rotation.from_matrix(d[:3,:3]).magnitude())))
    rms=lambda v:float(np.sqrt(np.mean(np.square(v)))) if len(v) else None
    return dict(matched=len(matched),ate_rmse_m=rms(ate),rpe_translation_rmse_m=rms([x for x,y in pairs]),rpe_rotation_rmse_deg=rms([y for x,y in pairs]),rpe_pairs=len(pairs))


def read_sequence(archive, directory):
    """Extract only regular index/image members under fixed root, with size bounds."""
    directory.mkdir(parents=True,exist_ok=True);seen=set();total=0
    with tarfile.open(archive,'r:gz') as tar:
        for m in tar:
            p=PurePosixPath(m.name);parts=p.parts
            if len(parts)<2 or parts[0]!=ROOT:continue
            rel=PurePosixPath(*parts[1:])
            allowed=(len(rel.parts)==1 and rel.name in ('rgb.txt','depth.txt','groundtruth.txt')) or (len(rel.parts)==2 and rel.parts[0] in ('rgb','depth') and rel.suffix=='.png')
            if not allowed:continue
            if not m.isfile() or rel.name in ('.','..') or rel in seen or m.size>4_000_000:raise ValueError('Unexpected archive member')
            seen.add(rel);total+=m.size
            if total>1_500_000_000 or len(seen)>5000:raise ValueError('Archive limit')
            target=directory/str(rel);target.parent.mkdir(parents=True,exist_ok=True)
            with tar.extractfile(m) as f: target.write_bytes(f.read())
    return len(seen)


def image(root,name,kind):
    p=PurePosixPath(name)
    if len(p.parts)!=2 or p.parts[0]!=kind or p.suffix!='.png':raise ValueError('Unexpected index path')
    a=cv2.imread(str(root/name),cv2.IMREAD_UNCHANGED)
    if a is None:raise ValueError('Missing image')
    if kind=='rgb' and a.shape==(480,640,3) and a.dtype==np.uint8:return cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
    if kind=='depth' and a.shape==(480,640) and a.dtype==np.uint16:return a
    raise ValueError('Bad image layout')


def run(archive, work):
    cv2.setNumThreads(1);cv2.setRNGSeed(7)
    with archive.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    count=read_sequence(archive,work)
    rgb=listing((work/'rgb.txt').read_text(),2);dep=listing((work/'depth.txt').read_text(),2)
    matched=pair(rgb,dep);selected=matched[::3]
    if len(selected)<100:raise ValueError('Insufficient paired sequence')
    est=[np.eye(4)];times=[selected[0][0]];inliers=[];res=[];failure=None
    a,da=image(work,selected[0][1],'rgb'),image(work,selected[0][3],'depth')
    for t,r,td,d in selected[1:]:
        b,db=image(work,r,'rgb'),image(work,d,'depth')
        try:
            if t-times[-1]>.25:raise ValueError('RGB gap exceeds 250 ms')
            T,n,err=estimate(a,da,b)
        except (ValueError,cv2.error) as exc:failure=dict(timestamp=t,reason=str(exc));break
        est.append(est[-1]@np.linalg.inv(T));times.append(t);inliers.append(n);res.append(err);a,da=b,db
    # Load reference only after estimates have been produced. No fitted scale or global alignment.
    ref=reference(listing((work/'groundtruth.txt').read_text(),8),times)
    return dict(scope='Physical TUM fr1_xyz sequential RGB-D VO pilot; no loop closure or mapping claim.',archive_sha256=digest,archive_bytes=archive.stat().st_size,extracted_members=count,rgb_frames=len(rgb),depth_frames=len(dep),paired_frames=len(matched),selected_frames=len(selected),tracked_frames=len(est),first_failure=failure,completed=len(est)==len(selected),max_pair_dt_s=max(abs(t-td) for t,_,td,_ in matched),median_inliers=float(np.median(inliers)) if inliers else None,median_reprojection_rmse_px=float(np.median(res)) if res else None,metrics=evaluate(est,ref),limitations=['Fixed every-third matched RGB frame; 20 ms RGB-depth tolerance, nominal ROS K and original 5000 depth scale as recommended by TUM.','First accepted pair failure stops trajectory, no reference-assisted recovery; report coverage with error. Reference interpolated offline only for evaluation, aligned at first matched pose.','Adjacent-frame RPE on accepted prefix, not standardized 1 s RPE. One simple sequence; no generalization or SLAM claim.'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('--work',type=Path,required=True);a=p.parse_args();print(json.dumps(run(a.archive,a.work),indent=2,allow_nan=False))

"""Generate reproducible *idealized* marker-identity stereo JSON sample. No occlusion modeling."""
import json,pathlib,sys
import numpy as np
from scipy.spatial.transform import Rotation
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'src'))
from spinar.geometry import look_at

def main():
    rng=np.random.default_rng(123)
    K=np.array([[1050,0,360],[0,1050,270],[0,0,1]],float)
    ca=look_at([-.75,-1.7,1.55],[.1,0,.32],K)
    cb=look_at([.85,-1.7,1.55],[.1,0,.32],K)
    outdir=pathlib.Path(__file__).resolve().parents[1]/'examples';outdir.mkdir(exist_ok=True)
    np.savez(outdir/'ideal_stereo_table.npz',K_a=K,K_b=K,d_a=np.zeros(5),d_b=np.zeros(5),
             R_a=ca.R,R_b=cb.R,t_a=ca.t,t_b=cb.t,
             camera_frame_note='synthetic table world only')
    dots=np.array([[.018,.004,.007],[-.011,.012,.012],[.009,-.017,.004],
                   [-.003,-.010,.017],[-.016,-.008,-.009],[.002,.015,-.012],
                   [.011,.003,-.016],[-.012,.015,-.003]])
    dots*=.020/np.linalg.norm(dots,axis=1)[:,None]
    body={f'm{i}':v.tolist() for i,v in enumerate(dots)}
    w=np.array([40,320,100.],float);dt=.002
    frames=[]
    for f in range(12):
        t=f*dt
        c=np.array([-.12,0,.3])+np.array([9.,.35,.5])*t
        P=(Rotation.from_rotvec(w*t).as_matrix()@dots.T).T+c
        A=ca.project(P)+rng.normal(0,.06,(len(P),2))
        B=cb.project(P)+rng.normal(0,.06,(len(P),2))
        frames.append(dict(time_s=t,A={f'm{i}':x.tolist() for i,x in enumerate(A)},
                                B={f'm{i}':x.tolist() for i,x in enumerate(B)}))
    doc={'note':'IDEALIZED, all marker IDs known, all 8 markers visible; no physical dataset',
         'ground_truth_omega_rad_s':w.tolist(),'marker_body_m':body,'frames':frames}
    (outdir/'ideal_labeled_markers.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding='utf8')
    print('Generated synthetic example dataset in',outdir)

if __name__=='__main__':main()

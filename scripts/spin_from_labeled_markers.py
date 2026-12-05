"""Spin estimator from time-indexed CORRESPONDED, MANUALLY/externally labeled 2D marker pixels.
Input JSON: {"marker_body_m":{"A":[x,y,z],...}, "frames":[{"time_s":...,
"A":{"A":[u,v],...}, "B":{"A":[u,v],...}},...]}
Rows with <3 marker IDs seen in both cameras are skipped. No automatic marker matching.
Run: python scripts/spin_from_labeled_markers.py --input labels.json --calib stereo_table.npz
"""
import argparse,json,pathlib,sys
import cv2,numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'src'))
from spinar.geometry import Camera,triangulate_two
from spinar.spin import kabsch_pose,angular_velocity_world,rpm

def process(data,ca,cb):
    body=data['marker_body_m']; previous=None;result=[]
    for frame in data['frames']:
        t=float(frame['time_s']);shared=sorted(set(frame['A']).intersection(frame['B']).intersection(body))
        xyz=[];base=[];reproj=[]
        for tag in shared:
            try:
                p,e,angle=triangulate_two(ca,cb,frame['A'][tag],frame['B'][tag])
                if e<2.0 and angle>10:
                    base.append(body[tag]);xyz.append(p);reproj.append(e)
            except ValueError:
                pass
        if len(xyz)<3:continue
        try:R,center,fit=kabsch_pose(base,xyz)
        except ValueError:continue
        omega=None;rpm_value=None
        if previous is not None and t>previous[0]:
            omega=angular_velocity_world(previous[1],R,t-previous[0])
            rpm_value=rpm(omega)
        row={'t_s':t,'center_m':center.round(5).tolist(),'markers':len(xyz),
             'marker_fit_m':round(fit,7),'reprojection_px':round(float(np.mean(reproj)),4),
             'omega_rad_s':None if omega is None else omega.round(3).tolist(),
             'rpm':None if rpm_value is None else round(rpm_value,1)}
        result.append(row);previous=(t,R)
    return result

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--input',required=True)
    a.add_argument('--calib',required=True);a.add_argument('--out',default='spin_results.jsonl')
    x=a.parse_args();d=np.load(x.calib)
    aa=Camera(d['K_a'],d['R_a'],d['t_a'],d['d_a'])
    bb=Camera(d['K_b'],d['R_b'],d['t_b'],d['d_b'])
    frames=process(json.loads(pathlib.Path(x.input).read_text(encoding='utf8')),aa,bb)
    with open(x.out,'w',encoding='utf8') as o:
        for frame in frames:o.write(json.dumps(frame,ensure_ascii=False)+'\n')
    print('saved',len(frames),'estimated frame poses to',x.out)
    if frames:print('last:',frames[-1])

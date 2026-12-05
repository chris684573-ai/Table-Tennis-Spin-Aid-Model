"""Minimal REAL video p/v prototype. Orange ball only; 2 synchronized same-FPS video files.
NOT a spin estimator. Real high FPS requires PySpin timestamps and hardware trigger.
Run: python scripts/replay_stereo_video.py --a A.mp4 --b B.mp4 \
 --calib config/stereo_table.npz --fps 240 --out results.jsonl
"""
import argparse,json,pathlib,sys
import cv2,numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'src'))
from spinar.geometry import Camera,triangulate_two
from spinar.tracking import Kalman3D

def orange_ball_center(im):
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
    mask=cv2.inRange(hsv,np.array([4,85,80]),np.array([24,255,255]))
    mask=cv2.morphologyEx(mask,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    cnts,_=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    candidates=[]
    for c in cnts:
        area=cv2.contourArea(c)
        if area<8:continue
        (x,y),r=cv2.minEnclosingCircle(c)
        if r<2 or r>150:continue
        circularity=area/(np.pi*r*r)
        if 0.4<circularity<1.2:candidates.append((area,x,y))
    if not candidates:return None
    _,x,y=max(candidates)
    return np.array([x,y])

def run(args):
    calib=np.load(args.calib)
    a=Camera(calib['K_a'],calib['R_a'],calib['t_a'],calib['d_a'])
    b=Camera(calib['K_b'],calib['R_b'],calib['t_b'],calib['d_b'])
    va=cv2.VideoCapture(args.a);vb=cv2.VideoCapture(args.b)
    if not va.isOpened() or not vb.isOpened():raise ValueError('Cannot open video(s)')
    if args.fps<=0:raise ValueError('fps must be positive')
    kf=None;last_frame=None;count=0
    with open(args.out,'w',encoding='utf8') as fd:
        while True:
            oka,ia=va.read();okb,ib=vb.read()
            if not oka or not okb:break
            ua=orange_ball_center(ia);ub=orange_ball_center(ib)
            if ua is not None and ub is not None:
                try:
                    p,reproj,angle=triangulate_two(a,b,ua,ub)
                except ValueError:
                    p=None
                if p is not None and reproj<2. and angle>10:
                    if kf is None:
                        kf=Kalman3D(p,pos_std=.005)
                    else:
                        dt=(count-last_frame)/args.fps
                        if dt<=.2:kf.predict(dt);kf.update(p)
                        else:kf=Kalman3D(p,pos_std=.005)
                    last_frame=count
                    row={'frame':count,'t_seconds':count/args.fps,
                         'position_m':kf.state[:3].round(5).tolist(),
                         'velocity_m_s':kf.state[3:].round(4).tolist(),
                         'reprojection_px':round(reproj,3),'ray_angle_deg':round(angle,2),
                         'spin_observed':False}
                    fd.write(json.dumps(row,ensure_ascii=False)+'\n')
                    if count%max(1,int(args.fps//4))==0:print(row)
            count+=1
            if args.max_frames>0 and count>=args.max_frames:break
    va.release();vb.release()
    print('Processed',count,'frame pairs. Orange-ball HSV baseline; no rpm estimation.')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for flag in ('--a','--b','--calib'):ap.add_argument(flag,required=True)
    ap.add_argument('--fps',type=float,default=240.)
    ap.add_argument('--out',default='results.jsonl')
    ap.add_argument('--max-frames',type=int,default=0)
    run(ap.parse_args())

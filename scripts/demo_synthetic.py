"""RUN: python scripts/demo_synthetic.py [--udp 127.0.0.1:5055]
Synthetic idealized ID-labelled spherical marker dots; does NOT include occlusion or ball detection.
"""
import argparse, pathlib, sys, socket
import numpy as np
from scipy.spatial.transform import Rotation
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'src'))
from spinar.geometry import look_at,triangulate_two
from spinar.spin import kabsch_pose,angular_velocity_world,rpm
from spinar.tracking import Kalman3D
from spinar.packet import make_packet,serialize


def run(host=None,port=5055,seed=12):
    rng=np.random.default_rng(seed)
    K=np.array([[1050.,0.,360.],[0.,1050.,270.],[0.,0.,1.]])
    target=np.array([0.1,0.0,0.32])
    cam_a=look_at([-0.75,-1.7,1.55],target,K)
    cam_b=look_at([0.85,-1.7,1.55],target,K)
    marker_body=np.array([[0.018,0.004,0.007],[-0.011,0.012,0.012],
                          [0.009,-0.017,0.004],[-0.003,-0.010,0.017],
                          [-0.016,-0.008,-0.009],[0.002,0.015,-0.012],
                          [0.011,0.003,-0.016],[-0.012,0.015,-0.003]],float)
    marker_body *= 0.020/np.linalg.norm(marker_body,axis=1)[:,None]
    omega_gt=np.array([40.,320.,100.]);vel_gt=np.array([9.,0.35,0.5])
    dt=0.002
    kalman=None;last_R=None;rotations=[]; errors=[]
    sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM) if host else None
    for frame in range(12):
        t=frame*dt
        center=np.array([-0.12,0.0,0.30])+vel_gt*t + np.array([0,0,-4.905*t*t])
        rot=Rotation.from_rotvec(omega_gt*t).as_matrix()
        pts=(rot@marker_body.T).T+center
        pa=cam_a.project([center])[0]+rng.normal(0,0.09,2)
        pb=cam_b.project([center])[0]+rng.normal(0,0.09,2)
        center_est,err,angle=triangulate_two(cam_a,cam_b,pa,pb)
        errors.append(np.linalg.norm(center-center_est))
        if kalman is None:kalman=Kalman3D(center_est,pos_std=.001)
        else:kalman.predict(dt);kalman.update(center_est,observed_std=.001)
        # Simulate PERFECT marker IDs and all markers visible: not a real vision pipeline.
        measured=[]
        for p in pts:
            qa=cam_a.project([p])[0]+rng.normal(0,0.07,2)
            qb=cam_b.project([p])[0]+rng.normal(0,0.07,2)
            measured.append(triangulate_two(cam_a,cam_b,qa,qb)[0])
        estimated_R,estimated_center,marker_fit=kabsch_pose(marker_body,measured)
        if last_R is not None:
            rotations.append(angular_velocity_world(last_R,estimated_R,dt))
        last_R=estimated_R
        estimated_omega=np.mean(rotations[-5:],axis=0) if rotations else np.zeros(3)
        if sock:
            packet=make_packet(kalman.state[:3],kalman.state[3:],estimated_omega,
                               0.85 if len(rotations)>=4 else 0.20,frame)
            sock.sendto(serialize(packet),(host,port))
        if frame in (0,3,7,11):
            print(f'frame={frame:02d} xyz(m)={np.round(center_est,4)} '
                  f'reproj_rmse_px={err:.3f}, ray_angle={angle:.1f}°  '
                  f'RPM={rpm(estimated_omega):.0f}')
    if sock:sock.close()
    print(f'GT spin = {rpm(omega_gt):.1f} RPM; mean estimated spin = '
          f'{rpm(np.mean(rotations[-5:],axis=0)):.1f} RPM')
    print(f'3D center mean error = {1000*np.mean(errors):.2f} mm (synthetic only)')
    print('NOT VERIFIED ON REAL BALLS: marker visibility, ID association, time sync, optics still TODO.')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--udp',help='IP:port for receiver, e.g. 127.0.0.1:5055')
    args=ap.parse_args()
    ip,port=(args.udp.rsplit(':',1) if args.udp else (None,5055))
    run(ip,int(port))

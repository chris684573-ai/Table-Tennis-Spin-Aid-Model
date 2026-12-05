import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import numpy as np
from scipy.spatial.transform import Rotation
from spinar.geometry import look_at,triangulate_two
from spinar.spin import angular_velocity_world,kabsch_pose,rpm,spin_components
from spinar.physics import advance
from spinar.tracking import Kalman3D
from spinar.packet import make_packet,serialize

def test_triangulate_exact():
    K=np.array([[1200,0,360],[0,1200,270],[0,0,1.]],float)
    target=[0,0,.3]
    a=look_at([-.7,-1.9,1.5],target,K)
    b=look_at([.8,-1.8,1.5],target,K)
    xyz=np.array([.12,.04,.31]);p1=a.project([xyz])[0];p2=b.project([xyz])[0]
    got,err,angle=triangulate_two(a,b,p1,p2)
    assert np.linalg.norm(got-xyz)<1e-8
    assert err<1e-8 and angle>5

def test_pose_spin():
    pts=np.array([[.01,.015,.005],[-.01,.007,.015],[.02,-.001,.002],[-.01,-.016,-.005]])
    w=np.array([30.,80.,120.]);dt=.003
    rot=Rotation.from_rotvec(w*dt).as_matrix()
    p=np.array([.1,.2,.4])
    RR,tt,err=kabsch_pose(pts,(rot@pts.T).T+p)
    assert np.linalg.norm(tt-p)<1e-8 and err<1e-8
    assert np.linalg.norm(angular_velocity_world(np.eye(3),RR,dt)-w)<1e-6
    assert abs(rpm([0,2*np.pi,0])-60)<1e-10
    assert spin_components([0,200,30],[8,0,0])['topspin_rad_s']>0

def test_filter_packet_physics():
    k=Kalman3D([0,0,.2]);k.predict(.01);k.update([.1,0,.2])
    assert np.all(np.isfinite(k.state))
    p,v=advance([0,0,.3],[5,0,0],[0,0,0],.01)
    assert p[2]<.3
    packet=make_packet([0,0,.2],[5,0,0],[0,3,1],.75,3)
    assert b'"schema":1' in serialize(packet)

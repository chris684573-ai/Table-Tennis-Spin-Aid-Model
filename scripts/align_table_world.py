"""Align current stereo calibration (camera-A world) to true table world.
You must supply 6+ world-coordinate 3D reference points and their observed pixels
in camera A as JSON: {"world_points_m": [[x,y,z],...], "pixels_A": [[u,v],...]}
E.g. corners at z=0, plus points ABOVE table plane to avoid flat ambiguity.
Run: python scripts/align_table_world.py --calib config/stereo.npz \
 --points config/table_points.json --out config/stereo_table.npz
"""
import argparse,json,pathlib,sys
import numpy as np
import cv2

def run(calib_file,points_file,out):
    d=np.load(calib_file)
    p=json.loads(pathlib.Path(points_file).read_text(encoding='utf8'))
    world=np.asarray(p['world_points_m'],np.float64)
    pixel=np.asarray(p['pixels_A'],np.float64)
    if world.ndim!=2 or world.shape[1]!=3 or world.shape[0]<6 or pixel.shape!=(world.shape[0],2):
        raise ValueError('Supply >=6 known world points and matching pixels')
    ok,rvec,tvec,inliers=cv2.solvePnPRansac(world,pixel,d['K_a'],d['d_a'],
                                            reprojectionError=2.0,iterationsCount=500,
                                            flags=cv2.SOLVEPNP_ITERATIVE)
    if not ok or inliers is None or len(inliers)<6:
        raise ValueError('PnP failed; improve 3D reference points')
    Ra,_=cv2.Rodrigues(rvec);ta=tvec.reshape(3)
    # old stereo: X_B=R_ba*X_A + t_ba; new: X_A=Ra*X_world+ta
    Rb=d['R_b']@Ra;tb=d['R_b']@ta+d['t_b'].reshape(3)
    outd={k:d[k] for k in d.files}
    outd.update(R_a=Ra,t_a=ta,R_b=Rb,t_b=tb,
                camera_frame_note='table-centered-world x receiver, y receiver-right, z up')
    outpath=pathlib.Path(out);outpath.parent.mkdir(exist_ok=True,parents=True)
    np.savez(outpath,**outd)
    print(f'PnP inliers {len(inliers)}/{len(world)}; saved world-aligned {outpath}')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--calib',required=True);ap.add_argument('--points',required=True)
    ap.add_argument('--out',default='config/stereo_table.npz')
    a=ap.parse_args();run(a.calib,a.points,a.out)

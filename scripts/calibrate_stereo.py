"""Run camera calibration from SYNCHRONIZED chessboard image pairs.
Example: python scripts/calibrate_stereo.py --left 'data/calib/A/*.png' --right 'data/calib/B/*.png' \
 --cols 9 --rows 6 --square-m 0.025 --out config/stereo.npz
IMPORTANT: Output world frame is camera A optical frame, NOT table frame.
"""
import argparse,glob,pathlib
import numpy as np
import cv2

def run(left_glob,right_glob,cols,rows,square_m,out):
    left=sorted(glob.glob(left_glob));right=sorted(glob.glob(right_glob))
    if len(left)<12 or len(right)<12 or len(left)!=len(right):
        raise ValueError('Need >=12 paired images per camera with matching order')
    board=(cols,rows)
    model=np.zeros((cols*rows,3),np.float32)
    model[:,:2]=np.mgrid[0:cols,0:rows].T.reshape(-1,2)*square_m
    obj=[];left_pts=[];right_pts=[];size=None
    for fa,fb in zip(left,right):
        a=cv2.imread(fa,cv2.IMREAD_GRAYSCALE)
        b=cv2.imread(fb,cv2.IMREAD_GRAYSCALE)
        if a is None or b is None or a.shape!=b.shape:
            raise ValueError(f'Missing images or sizes mismatch: {fa}, {fb}')
        size=(a.shape[1],a.shape[0])
        ok_a,ca=cv2.findChessboardCornersSB(a,board)
        ok_b,cb=cv2.findChessboardCornersSB(b,board)
        if ok_a and ok_b:
            obj.append(model.copy());left_pts.append(ca);right_pts.append(cb)
    print(f'usable paired checkerboards: {len(obj)}/{len(left)}')
    if len(obj)<12:
        raise ValueError('Need >=12 simultaneously visible diverse chessboard poses')
    errA,KA,dA,_,_=cv2.calibrateCamera(obj,left_pts,size,None,None)
    errB,KB,dB,_,_=cv2.calibrateCamera(obj,right_pts,size,None,None)
    errStereo,KA,dA,KB,dB,R,T,_,_=cv2.stereoCalibrate(
        obj,left_pts,right_pts,KA,dA,KB,dB,size,flags=cv2.CALIB_FIX_INTRINSIC,
        criteria=(cv2.TERM_CRITERIA_EPS+cv2.TERM_CRITERIA_MAX_ITER,100,1e-7))
    # Stereo gives B camera coord = R @ A camera coord + T.
    outpath=pathlib.Path(out);outpath.parent.mkdir(parents=True,exist_ok=True)
    np.savez(outpath,K_a=KA,K_b=KB,d_a=dA,d_b=dB,
             R_a=np.eye(3),t_a=np.zeros(3),R_b=R,t_b=T.reshape(3),
             image_size=np.asarray(size),square_size_m=square_m,
             camera_frame_note='camera-A-is-world-until-table-PnP')
    print(f'mono RMS A={errA:.3f}px B={errB:.3f}px; stereo RMS={errStereo:.3f}px')
    print(f'stereo baseline={np.linalg.norm(T)*1000:.1f} mm; saved {outpath}')
    print('WARNING: position is in camera A optical coordinates until alignment with table.')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--left',required=True);ap.add_argument('--right',required=True)
    ap.add_argument('--cols',type=int,default=9);ap.add_argument('--rows',type=int,default=6)
    ap.add_argument('--square-m',type=float,default=.025);ap.add_argument('--out',default='config/stereo.npz')
    a=ap.parse_args();run(a.left,a.right,a.cols,a.rows,a.square_m,a.out)

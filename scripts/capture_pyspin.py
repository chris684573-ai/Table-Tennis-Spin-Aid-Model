"""FLIR Spinnaker/PySpin hardware-trigger bring-up; NOT full-rate recorder.
Requires vendor-installed PySpin matching OS/Python and two FLIR cameras.
Safe initial test: use Pico's 500Hz sync, write only 12 frames per camera.
Run: python scripts/capture_pyspin.py --out captured --frames 12 --exposure-us 50
Untested on physical hardware: verify installed Spinnaker API/camera firmware.
"""
import argparse,csv,pathlib,time
import cv2

def run(out,frames,exposure_us):
    import PySpin
    system=PySpin.System.GetInstance()
    cams=system.GetCameras()
    if cams.GetSize()!=2:
        cams.Clear();system.ReleaseInstance()
        raise RuntimeError('Expected exactly two compatible FLIR cameras')
    out=pathlib.Path(out);out.mkdir(parents=True,exist_ok=True)
    initialized=[]
    try:
        for idx in range(2):
            cam=cams.GetByIndex(idx)
            cam.Init();initialized.append(cam)
            cam.TriggerMode.SetValue(PySpin.TriggerMode_Off)
            cam.AcquisitionMode.SetValue(PySpin.AcquisitionMode_Continuous)
            cam.ExposureAuto.SetValue(PySpin.ExposureAuto_Off)
            cam.ExposureTime.SetValue(exposure_us)
            cam.GainAuto.SetValue(PySpin.GainAuto_Off)
            cam.PixelFormat.SetValue(PySpin.PixelFormat_Mono8)
            cam.TriggerSelector.SetValue(PySpin.TriggerSelector_FrameStart)
            cam.TriggerSource.SetValue(PySpin.TriggerSource_Line0)
            cam.TriggerActivation.SetValue(PySpin.TriggerActivation_RisingEdge)
            cam.TriggerMode.SetValue(PySpin.TriggerMode_On)
        for cam in initialized:cam.BeginAcquisition()
        with (out/'timestamps.csv').open('w',newline='') as f:
            writer=csv.writer(f);writer.writerow(['camera_index','frame','camera_timestamp_ns','host_monotonic_ns'])
            for j in range(frames):
                for i,cam in enumerate(initialized):
                    im=cam.GetNextImage(3000)
                    try:
                        if im.IsIncomplete():raise RuntimeError(f'Incomplete image from camera {i}')
                        now=time.monotonic_ns()
                        ts=im.GetTimeStamp()
                        image=im.GetNDArray().copy()
                        cv2.imwrite(str(out/f'cam{i}_{j:04d}.png'),image)
                        writer.writerow([i,j,ts,now])
                    finally:
                        im.Release()
        print('Captured diagnostics. Compare timestamps & frame IDs; never pair by Python loop timing in production.')
    finally:
        for cam in initialized:
            try:cam.EndAcquisition()
            except Exception:pass
            try:cam.DeInit()
            except Exception:pass
        cams.Clear();system.ReleaseInstance()

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',default='captured');p.add_argument('--frames',type=int,default=12)
    p.add_argument('--exposure-us',type=float,default=50)
    a=p.parse_args();run(a.out,a.frames,a.exposure_us)

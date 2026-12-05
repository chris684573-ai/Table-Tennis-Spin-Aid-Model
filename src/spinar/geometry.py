"""Geometry only. World coords: x toward receiver, y to receiver's right, z upward (metres).
For each camera: P_cam = R_cw @ P_world + t_cw; camera optical +Z forward.
"""
from dataclasses import dataclass
import numpy as np
import cv2

@dataclass(frozen=True)
class Camera:
    K: np.ndarray
    R: np.ndarray
    t: np.ndarray
    dist: np.ndarray

    def project(self, world_points):
        pts = np.asarray(world_points, dtype=np.float64).reshape(-1, 3)
        rvec, _ = cv2.Rodrigues(self.R.astype(np.float64))
        pixels, _ = cv2.projectPoints(pts, rvec, np.asarray(self.t, dtype=float).reshape(3, 1),
                                       np.asarray(self.K, dtype=float), np.asarray(self.dist, dtype=float))
        return pixels.reshape(-1, 2)

    def center(self):
        return -self.R.T @ self.t.reshape(3)


def look_at(center, target, K, world_up=(0., 0., 1.)):
    center = np.asarray(center, float)
    forward = np.asarray(target, float) - center
    forward /= np.linalg.norm(forward)
    right = np.cross(forward, world_up)
    right /= np.linalg.norm(right)
    down = np.cross(forward, right)
    R = np.stack([right, down, forward])
    return Camera(np.asarray(K, float), R, -R @ center, np.zeros(5))


def triangulate_two(cam_a: Camera, cam_b: Camera, pixel_a, pixel_b):
    """Calibrated two-view DLT. Returns (X_world_m, reprojection_rmse_px, ray_angle_deg).
    Raises ValueError for poor geometry/behind-camera; caller should also gate confidence.
    """
    u = []
    for cam, px in ((cam_a, pixel_a), (cam_b, pixel_b)):
        norm = cv2.undistortPoints(np.asarray(px, dtype=np.float64).reshape(1, 1, 2),
                                  cam.K, cam.dist).reshape(2)
        u.append(norm)
    P1 = np.column_stack((cam_a.R, cam_a.t.reshape(3)))
    P2 = np.column_stack((cam_b.R, cam_b.t.reshape(3)))
    A = np.stack([u[0][0]*P1[2]-P1[0], u[0][1]*P1[2]-P1[1],
                  u[1][0]*P2[2]-P2[0], u[1][1]*P2[2]-P2[1]])
    _, _, vh = np.linalg.svd(A)
    h = vh[-1]
    if abs(h[-1]) < 1e-12:
        raise ValueError('Triangulation at infinity')
    xyz = h[:3] / h[3]
    if (cam_a.R @ xyz + cam_a.t.reshape(3))[2] <= 0 or (cam_b.R @ xyz + cam_b.t.reshape(3))[2] <= 0:
        raise ValueError('Point behind camera')
    ea = cam_a.project([xyz])[0] - np.asarray(pixel_a, float)
    eb = cam_b.project([xyz])[0] - np.asarray(pixel_b, float)
    rmse_px = float(np.sqrt((ea @ ea + eb @ eb) / 4))
    ra, rb = xyz - cam_a.center(), xyz - cam_b.center()
    cosine = np.clip(float(ra @ rb / (np.linalg.norm(ra)*np.linalg.norm(rb))), -1., 1.)
    angle_deg = float(np.degrees(np.arccos(cosine)))
    return xyz, rmse_px, angle_deg

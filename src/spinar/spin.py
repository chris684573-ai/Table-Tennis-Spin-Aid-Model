"""Rigid pose and angular velocity from CORRESPONDED visible surface marker positions.
No automatic ID matching is implemented here. Units: metre, second, rad/s.
"""
import numpy as np
from scipy.spatial.transform import Rotation


def kabsch_pose(marker_body, marker_world):
    a = np.asarray(marker_body, float)
    b = np.asarray(marker_world, float)
    if a.shape != b.shape or a.ndim != 2 or a.shape[1] != 3 or a.shape[0] < 3:
        raise ValueError('Need at least three matched non-collinear 3D points')
    ac, bc = a.mean(axis=0), b.mean(axis=0)
    H = (a - ac).T @ (b - bc)
    u, s, vt = np.linalg.svd(H)
    if s[1] < 1e-10:
        raise ValueError('Marker arrangement is degenerate')
    V = vt.T
    D = np.eye(3)
    D[2, 2] = np.linalg.det(V @ u.T)
    R = V @ D @ u.T
    p = bc - R @ ac
    errors = np.linalg.norm((R @ a.T).T + p - b, axis=1)
    return R, p, float(np.sqrt(np.mean(errors**2)))


def angular_velocity_world(rotation_prev, rotation_now, delta_seconds):
    """R(t+dt) R(t)^T = Exp([omega_world]*dt). Only valid if <pi rad per step."""
    if not 0 < delta_seconds:
        raise ValueError('delta_seconds must be positive')
    delta = np.asarray(rotation_now) @ np.asarray(rotation_prev).T
    return Rotation.from_matrix(delta).as_rotvec() / delta_seconds


def rpm(omega_rad_per_second):
    return float(np.linalg.norm(omega_rad_per_second) * 60. / (2. * np.pi))


def spin_components(omega, velocity):
    """Topspin positive relative to current horizontal flight direction; sidereal +z signed."""
    omega, vel = np.asarray(omega, float), np.asarray(velocity, float)
    horizontal = np.array([vel[0], vel[1], 0.])
    norm = np.linalg.norm(horizontal)
    if norm < 1e-9:
        return dict(topspin_rad_s=0., sidespin_rad_s=float(omega[2]))
    top_axis = np.cross(np.array([0.,0.,1.]), horizontal/norm)
    return dict(topspin_rad_s=float(omega @ top_axis), sidespin_rad_s=float(omega[2]))

"""Constant-velocity 3D Kalman: [x,y,z,vx,vy,vz]. SI units."""
import numpy as np

class Kalman3D:
    def __init__(self, initial_position, pos_std=0.005, acceleration_std=12.):
        self.state = np.r_[np.asarray(initial_position, float), np.zeros(3)]
        self.P = np.diag([pos_std**2]*3+[5.0**2]*3)
        self.pos_var = pos_std**2
        self.accel_std = acceleration_std

    def predict(self, dt):
        if not (0 < dt <= 0.2):
            raise ValueError('dt must be in (0,0.2] seconds; reset after long gaps')
        F = np.eye(6)
        F[:3,3:] = np.eye(3)*dt
        G = np.vstack((np.eye(3)*(dt**2/2), np.eye(3)*dt))
        Q = (self.accel_std**2)*(G@G.T)
        self.state = F @ self.state
        self.P = F @ self.P @ F.T + Q
        return self.state.copy()

    def update(self, measurement, observed_std=None):
        z = np.asarray(measurement, float).reshape(3)
        H = np.hstack((np.eye(3), np.zeros((3,3))))
        R = np.eye(3)*(float(observed_std)**2 if observed_std is not None else self.pos_var)
        residual = z - H@self.state
        S = H@self.P@H.T + R
        K = np.linalg.solve(S, H@self.P).T
        self.state += K@residual
        I = np.eye(6)
        self.P = (I-K@H)@self.P@(I-K@H).T + K@R@K.T
        return self.state.copy()

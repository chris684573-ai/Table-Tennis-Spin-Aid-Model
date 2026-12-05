"""Illustrative flight with gravitational, drag, Magnus force. Coefficients MUST be fitted.
No collision or racket contact implemented. SI units.
"""
import numpy as np

RHO_AIR = 1.20
BALL_MASS_KG = 0.0027
BALL_RADIUS_M = 0.020
AREA = np.pi*BALL_RADIUS_M**2

def acceleration(velocity, omega, cd=0.45, cl=0.):
    v = np.asarray(velocity, float)
    w = np.asarray(omega, float)
    speed = np.linalg.norm(v)
    gravity = np.array([0.,0.,-9.81])
    if speed < 1e-8:
        return gravity
    drag = -(RHO_AIR*AREA*cd/(2*BALL_MASS_KG))*speed*v
    wnorm = np.linalg.norm(w)
    magnus = np.zeros(3) if wnorm < 1e-8 else (RHO_AIR*AREA*cl/(2*BALL_MASS_KG))*speed*np.cross(w/wnorm,v)
    return gravity+drag+magnus

def advance(position, velocity, omega, dt, cd=0.45, cl=0., substeps=4):
    p = np.asarray(position, float).copy(); v = np.asarray(velocity, float).copy()
    if not 0 <= dt <= .2 or not 1 <= substeps <= 100:
        raise ValueError('Invalid dt or substeps')
    h = dt/substeps
    def rhs(s):
        vel=s[3:]
        return np.r_[vel, acceleration(vel,omega,cd,cl)]
    s=np.r_[p,v]
    for _ in range(substeps):
        k1=rhs(s);k2=rhs(s+h*k1/2);k3=rhs(s+h*k2/2);k4=rhs(s+h*k3)
        s=s+h*(k1+2*k2+2*k3+k4)/6
    return s[:3],s[3:]

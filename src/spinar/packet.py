"""Versioned data contract. JSON packets are designed for LAN prototypes, not safety-critical use."""
import json
import time
import numpy as np

def make_packet(position_m, velocity_m_s, omega_rad_s, confidence, frame_id, timestamp_ns=None):
    from .spin import rpm, spin_components
    position = np.asarray(position_m, float)
    velocity = np.asarray(velocity_m_s, float)
    omega = np.asarray(omega_rad_s, float)
    if not all(np.all(np.isfinite(x)) for x in (position,velocity,omega)):
        raise ValueError('Non-finite input')
    return {
      'schema': 1,
      'frame_id': int(frame_id),
      'capture_time_ns': int(time.monotonic_ns() if timestamp_ns is None else timestamp_ns),
      'p': position.tolist(),
      'v': velocity.tolist(),
      'omega': omega.tolist(),
      'rpm': round(rpm(omega),2),
      'confidence': float(np.clip(confidence,0.,1.)),
      'components': spin_components(omega, velocity),
      'unit': 'm,m/s,rad/s'
    }

def serialize(packet):
    return json.dumps(packet, separators=(',',':'), ensure_ascii=False).encode('utf8')

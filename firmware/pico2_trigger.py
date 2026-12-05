"""MicroPython on RP2350/Pico 2: hardware PWM on GP2 -> two 5V buffer inputs.
ONE GP2 waveform fans out to BOTH SN74AHCT125 channels.
Edges start when this script runs. 500Hz (below Blackfly's 522fps maximum).
Opto-in camera pins must NOT be driven directly from Pico unless electrical limits checked.
"""
from machine import Pin,PWM
from time import sleep
trigger=PWM(Pin(2))
trigger.freq(500)
trigger.duty_u16(16384)  # about 25% HIGH, 1 pulse every 2ms
print('500Hz shared hardware trigger on GP2')
try:
    while True:
        sleep(1)
except KeyboardInterrupt:
    trigger.deinit()

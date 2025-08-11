#!/usr/bin/env python3
import time, RPi.GPIO as GPIO
TRIG, ECHO = 23, 24  # BCM (ECHO con divisor 5V->3.3V)
GPIO.setwarnings(False); GPIO.setmode(GPIO.BCM)
GPIO.setup(TRIG, GPIO.OUT, initial=GPIO.LOW)
GPIO.setup(ECHO, GPIO.IN)
time.sleep(0.05)

def read_cm(timeout=0.04):
    GPIO.output(TRIG, 1); time.sleep(10e-6); GPIO.output(TRIG, 0)
    t0=time.perf_counter()
    while GPIO.input(ECHO)==0:
        if time.perf_counter()-t0>timeout: return None
    t1=time.perf_counter()
    while GPIO.input(ECHO)==1:
        if time.perf_counter()-t1>timeout: return None
    return (time.perf_counter()-t1)*34300/2

try:
    while True:
        d=read_cm()
        print("raw:", "--" if d is None else f"{d:6.1f} cm")
        time.sleep(0.25)
except KeyboardInterrupt:
    pass
finally:
    GPIO.cleanup()

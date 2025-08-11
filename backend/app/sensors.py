import warnings
from gpiozero import DistanceSensor
from gpiozero.input_devices import DistanceSensorNoEcho
warnings.filterwarnings("ignore", category=DistanceSensorNoEcho)

TRIG = 23; ECHO = 24
_sensor = None

def setup():
    global _sensor
    if _sensor is None:
        _sensor = DistanceSensor(echo=ECHO, trigger=TRIG, max_distance=2.0, queue_len=1)

def measure_distance():
    if not _sensor: return None
    try: return round(_sensor.distance * 100.0, 2)
    except: return None

def measure_weight():
    return None  # desactivado

def cleanup():
    try:
        if _sensor: _sensor.close()
    except: pass

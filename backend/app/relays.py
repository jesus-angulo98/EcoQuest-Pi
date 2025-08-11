# app/relays.py
from gpiozero import OutputDevice

# IN1=GPIO26 (pin 37), IN2=GPIO22 (pin 15), IN3=GPIO16 (pin 36), IN4=GPIO18 (pin 12)
RELAY_PINS = [26, 22, 16, 18]

_relays = None  # ser� llenado en relays_init()

def relays_init():
    """Crea los objetos de rel� y los deja apagados (estado seguro)."""
    global _relays
    _relays = [OutputDevice(p, active_high=False, initial_value=False) for p in RELAY_PINS]
    for r in _relays:
        r.off()  # HIGH -> apagado en m�dulos active-low

def relays_all_off():
    if not _relays:
        return
    for r in _relays:
        r.off()

def relay_set(index: int, energize: bool):
    if not _relays:
        relays_init()
    _relays[index].on() if energize else _relays[index].off()

# app/keypad.py (version gpiozero)
from gpiozero import DigitalInputDevice, DigitalOutputDevice
from queue import SimpleQueue
import time, threading

# Mapa 4x4
KEYS = [['1','2','3','A'],
        ['4','5','6','B'],
        ['7','8','9','C'],
        ['*','0','#','D']]

# TUS PINES (BCM) � EXACTO a tu cableado
ROWS = [17, 10, 11, 13]     # F1..F4 -> salidas
COLS = [19, 20, 21, 25]     # C1..C4 -> entradas

# Si tu prueba "simple" funcion� sin pull-up, dejamos igual (pressed==1).
# Si ves falsas pulsaciones, cambia PULLUP=True y PRESSED_LEVEL=0.
PULLUP = False          # True -> usa resistor interno; False -> sin pull-up
PRESSED_LEVEL = 1       # con pull-up: 0; sin pull-up: 1

DEBOUNCE_MS = 60        # rebote
POLL_MS = 5

class Keypad:
    def __init__(self):
        self.q = SimpleQueue()
        self._stop = threading.Event()

        # Filas como salidas (apagadas)
        self.row_dev = [DigitalOutputDevice(p, active_high=True, initial_value=False) for p in ROWS]
        # Columnas como entradas (con/sin pull-up seg�n arriba)
        self.col_dev = [DigitalInputDevice(p, pull_up=PULLUP) for p in COLS]

        self._last_pressed = set()
        self._thr = threading.Thread(target=self._loop, daemon=True)

    def start(self): self._thr.start()
    def stop(self):
        self._stop.set()
        # apaga filas por si acaso
        for r in self.row_dev:
            try: r.off()
            except: pass

    def _loop(self):
        debounce_s = DEBOUNCE_MS/1000
        poll_s = POLL_MS/1000
        while not self._stop.is_set():
            pressed = set()
            for ri, r in enumerate(self.row_dev):
                r.on()                         # activa fila
                time.sleep(0.0005)
                for ci, c in enumerate(self.col_dev):
                    val = int(c.value)         # 0/1
                    if val == PRESSED_LEVEL:
                        pressed.add(KEYS[ri][ci])
                r.off()                        # desactiva fila

            new_keys = pressed - self._last_pressed
            if new_keys:
                time.sleep(debounce_s)
                # re-comprueba tras debounce
                stable = set()
                for ri, r in enumerate(self.row_dev):
                    r.on()
                    time.sleep(0.0005)
                    for ci, c in enumerate(self.col_dev):
                        val = int(c.value)
                        if val == PRESSED_LEVEL:
                            stable.add(KEYS[ri][ci])
                    r.off()
                # encola s�lo las que siguen presionadas
                for k in (new_keys & stable):
                    self.q.put(k)

            self._last_pressed = pressed
            time.sleep(poll_s)

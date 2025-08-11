#!/usr/bin/env python3
import json, time, threading, asyncio
from typing import Literal, Dict, Any, List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse, StreamingResponse

# IMPORTS internos del paquete
from .sensors import setup, measure_distance, measure_weight, cleanup
from .keypad  import Keypad
from .relays  import relays_init, relays_all_off, relay_set

# === ASGI app (lo que uvicorn busca: app.server:app) ===
app = FastAPI(title="Reciclaje Backend")

# CORS abierto (ajusta si hace falta)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)

# --- Config sencilla ---
ACTIVATE_CM = 25.0
NEAR_CM     = 8.0
FAR_CM      = 20.0
POLL_SEC    = 0.30
REFRACT_SEC = 0.8
IDLE_TO_WELCOME_SEC = 10

class Manager:
    def __init__(self):
        self.state: Literal["WELCOME","COUNT","ASK_QUIZ","QUIZ","CODE_ENTRY","THANKS","RANKINGS","ADMIN"] = "WELCOME"
        self.distance_cm: float|None = None
        self.weight: float|None = None
        self.count: int = 0
        self.total_count: int = 0
        self._last_dist: float|None = None
        self._last_cross = 0.0
        self._last_seen  = time.time()
        self._stop = threading.Event()
        self._lock = threading.Lock()

        self.keypad = Keypad()
        self.last_key: str|None = None
        self.quiz_questions: List[dict] = []
        self.quiz_idx = 0
        self.code_input = ""
        self.code_role: Literal["student","teacher"]|None = None

    def snapshot(self) -> Dict[str, Any]:
        with self._lock:
            quiz = None
            if self.state == "QUIZ" and self.quiz_idx < len(self.quiz_questions):
                q = self.quiz_questions[self.quiz_idx]
                quiz = {"text": q["text"], "A": q["opt_a"], "B": q["opt_b"], "C": q["opt_c"], "D": q["opt_d"],
                        "idx": self.quiz_idx+1, "total": len(self.quiz_questions)}
            return {
                "state": self.state,
                "distance_cm": self.distance_cm,
                "weight": self.weight,
                "count": self.count,
                "total_count": self.total_count,
                "last_key": self.last_key,
                "code_input": self.code_input if self.state=="CODE_ENTRY" else "",
                "quiz": quiz,
                "ts": time.time(),
                "idle_ms": int((time.time()-self._last_seen)*1000)
            }

    def reset_session(self):
        self.count = 0
        self.code_input = ""
        self.code_role = None
        self.quiz_questions = []
        self.quiz_idx = 0
        self._last_seen = time.time()

    def start(self):
        setup()
        relays_init()
        relays_all_off()
        self.keypad.start()
        threading.Thread(target=self._loop, daemon=True).start()
        threading.Thread(target=self._consume_keys, daemon=True).start()

    def stop(self):
        self._stop.set()
        self.keypad.stop()
        relays_all_off()
        cleanup()

    def _consume_keys(self):
        # lee teclas del keypad (si lo necesitas en tu flujo)
        while not self._stop.is_set():
            try:
                k = self.keypad.q.get(timeout=0.2)
                with self._lock:
                    self.last_key = k
                    self._last_seen = time.time()
            except Exception:
                pass

    def _loop(self):
        while not self._stop.is_set():
            d = measure_distance()
            w = measure_weight()  # si no usas peso, que retorne None en sensors.py
            now = time.time()
            with self._lock:
                self.distance_cm = d
                if w is not None:
                    self.weight = w

                # Auto-activaci�n por botella
                if self.state in ("WELCOME","RANKINGS"):
                    if d is not None and d < ACTIVATE_CM:
                        self.state = "COUNT"
                        self._last_seen = now

                # Conteo por cruce FAR->NEAR con refractario
                if self.state == "COUNT" and d is not None:
                    if (self._last_dist is not None and self._last_dist >= FAR_CM and d < NEAR_CM and
                        (now - self._last_cross) >= REFRACT_SEC):
                        self.count += 1
                        self.total_count += 1
                        self._last_cross = now
                        self._last_seen = now

                # Volver a WELCOME si no pasa nada
                if self.state == "COUNT":
                    too_far = (d is None) or (d > ACTIVATE_CM)
                    if too_far and (now - self._last_seen) > IDLE_TO_WELCOME_SEC:
                        self.reset_session()
                        self.state = "WELCOME"

                self._last_dist = d if d is not None else self._last_dist

            time.sleep(POLL_SEC)

mgr = Manager()

@app.on_event("startup")
def _on_start():
    mgr.start()

@app.on_event("shutdown")
def _on_stop():
    mgr.stop()

@app.get("/api/telemetry")
def api_telemetry():
    return JSONResponse(mgr.snapshot())

@app.get("/api/stream")
async def api_stream():
    async def gen():
        while True:
            yield f"data: {json.dumps(mgr.snapshot())}\n\n"
            await asyncio.sleep(0.5)
    return StreamingResponse(gen(), media_type="text/event-stream")

@app.post("/api/relay/{idx}/{state}")
def api_relay(idx: int, state: str):
    relay_set(idx, state.lower() in ("1","on","true","encender"))
    return {"ok": True}
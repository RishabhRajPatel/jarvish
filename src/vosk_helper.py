
from __future__ import annotations
import json
# Add at top
import os

# Inside __init__
real = os.path.abspath(model_path)
print(f"[VOSK] Loading model from: {real}")
if not os.path.isdir(real):
    raise RuntimeError(f"Vosk model path not found: {real}")
# existing: self.model = Model(model_path)


try:
    import sounddevice as sd
    from vosk import Model, KaldiRecognizer
except Exception:
    sd = None

class VoskSTT:
    def __init__(self, model_path: str, samplerate: int = 16000):
        if sd is None:
            raise RuntimeError("Vosk/sounddevice not installed")
        self.model = Model(model_path)
        self.samplerate = samplerate

    def listen_once(self, timeout: float = 8.0) -> str:
        rec = KaldiRecognizer(self.model, self.samplerate)
        rec.SetWords(True)
        text = ""
        def callback(indata, frames, time, status):
            nonlocal text
            if rec.AcceptWaveform(indata.tobytes()):
                res = json.loads(rec.Result())
                text = res.get("text", "")
        try:
            with sd.RawInputStream(samplerate=self.samplerate, blocksize=8000, dtype='int16', channels=1, callback=callback):
                sd.sleep(int(timeout * 1000))
        except Exception as e:
            print("Vosk error:", e)
        if not text:
            try:
                res = json.loads(rec.FinalResult())
                text = res.get("text", "")
            except Exception:
                pass
        return text.strip()

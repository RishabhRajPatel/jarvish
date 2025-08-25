
from __future__ import annotations
import numpy as np

try:
    import sounddevice as sd
    import librosa
except Exception:
    sd = None

class VoiceID:
    def __init__(self, samplerate: int = 16000, seconds: int = 3):
        self.samplerate = samplerate
        self.seconds = seconds
        self.reference = None

    def _record(self) -> np.ndarray:
        if sd is None:
            raise RuntimeError("sounddevice/librosa not installed")
        audio = sd.rec(int(self.seconds * self.samplerate), samplerate=self.samplerate, channels=1, dtype='float32')
        sd.wait()
        return audio.squeeze()

    def _embed(self, y: np.ndarray) -> np.ndarray:
        y = librosa.util.fix_length(y, size=self.samplerate*self.seconds)
        mfcc = librosa.feature.mfcc(y=y, sr=self.samplerate, n_mfcc=20)
        return mfcc.mean(axis=1)

    def enroll(self) -> bool:
        y = self._record()
        self.reference = self._embed(y)
        return True

    def verify(self, threshold: float = 0.8) -> bool:
        if self.reference is None:
            return False
        y = self._record()
        emb = self._embed(y)
        a, b = self.reference, emb
        sim = float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))
        return sim >= threshold

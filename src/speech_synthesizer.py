# src/speech_synthesizer.py
import pyttsx3, threading, queue

class TTSQueue:
    def __init__(self, rate=155, volume=0.8, voice_index=0):
        self.engine = None
        self.rate = rate
        self.volume = volume
        self.voice_index = voice_index
        self.q = queue.Queue()
        self.worker = threading.Thread(target=self._loop, daemon=True)
        self._init_engine()
        self.worker.start()

    def _init_engine(self):
        try:
            self.engine = pyttsx3.init()
            self.engine.setProperty("rate", self.rate)
            self.engine.setProperty("volume", self.volume)
            voices = self.engine.getProperty("voices")
            if voices and 0 <= self.voice_index < len(voices):
                self.engine.setProperty("voice", voices[self.voice_index].id)
        except Exception as e:
            print("TTS init error:", e)
            self.engine = None

    def _loop(self):
        while True:
            text = self.q.get()
            if text is None:
                break
            print(f"🔊 Assistant: {text}")
            if self.engine:
                try:
                    self.engine.say(text)
                    self.engine.runAndWait()
                except Exception as e:
                    print("TTS error:", e)
            self.q.task_done()

    def speak(self, text: str):
        if text:
            self.q.put(text)

# Backward-compatible helpers
_tts_singleton = None
def _get_tts():
    global _tts_singleton
    if _tts_singleton is None:
        _tts_singleton = TTSQueue()
    return _tts_singleton

def speak_response(text: str):
    _get_tts().speak(text)

# Optional class API for newer main.py
class VoiceSynth:
    def __init__(self, rate: int = 155, volume: float = 0.8, voice_index: int = 0):
        self._tts = TTSQueue(rate, volume, voice_index)
    def speak(self, text: str):
        self._tts.speak(text)

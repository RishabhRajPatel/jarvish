
import threading
import time

try:
    import pvporcupine
    from pvrecorder import PvRecorder
except Exception:
    pvporcupine = None
    PvRecorder = None

class WakeWordEngine:
    def __init__(self, access_key: str, keywords=("jarvis",), device_index: int | None = None):
        self.access_key = access_key
        self.keywords = keywords
        self.device_index = device_index
        self._porcupine = None
        self._recorder = None
        self._running = False
        self._thread = None

    def start(self, on_detect):
        if pvporcupine is None or PvRecorder is None:
            print("Wake-word not available (pvporcupine/pvrecorder not installed)")
            return False
        if self._running:
            return True

        self._porcupine = pvporcupine.create(access_key=self.access_key, keywords=list(self.keywords))
        self._recorder = PvRecorder(device_index=self.device_index, frame_length=self._porcupine.frame_length)
        self._recorder.start()
        self._running = True

        def loop():
            print("🔊 Wake-word listening (say one of:", ", ".join(self.keywords), ") ...")
            try:
                while self._running:
                    pcm = self._recorder.read()
                    result = self._porcupine.process(pcm)
                    if result >= 0:
                        try:
                            on_detect()
                        except Exception as e:
                            print("Wake callback error:", e)
                        time.sleep(0.8)
            except Exception as e:
                print("Wake loop error:", e)
            finally:
                self.stop()

        self._thread = threading.Thread(target=loop, daemon=True)
        self._thread.start()
        return True

    def stop(self):
        self._running = False
        try:
            if self._recorder:
                self._recorder.stop()
                self._recorder = None
        except Exception:
            pass
        try:
            if self._porcupine:
                self._porcupine.delete()
                self._porcupine = None
        except Exception:
            pass

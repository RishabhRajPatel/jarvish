# src/audio_listener.py
import speech_recognition as sr

class AudioListener:
    def __init__(self, timeout: int = 8, phrase_time_limit: int = 10):
        self.timeout = timeout
        self.phrase_time_limit = phrase_time_limit
        self.recognizer = sr.Recognizer()
        self.microphone = None
        try:
            self.microphone = sr.Microphone()
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
        except Exception as e:
            print("Microphone setup warning:", e)
            self.microphone = None

    def listen_once(self) -> str:
        if not self.microphone:
            try:
                print("⌨️ Mic unavailable. Type your command:")
                return input("> ").strip().lower()
            except Exception:
                return ""

        try:
            with self.microphone as source:
                print("🎤 Listening...")
                audio = self.recognizer.listen(
                    source,
                    timeout=self.timeout,
                    phrase_time_limit=self.phrase_time_limit
                )
            print("🔄 Processing speech...")
            text = self.recognizer.recognize_google(audio)
            print(f"📝 You said: '{text}'")
            return (text or "").lower().strip()
        except sr.WaitTimeoutError:
            print("⏰ Listening timeout")
            return ""
        except sr.UnknownValueError:
            print("❓ Could not understand audio")
            return ""
        except sr.RequestError as e:
            # Network/API error – return empty so caller can decide a fallback
            print("❌ STT request error:", e)
            return ""
        except Exception as e:
            print("❌ Unexpected STT error:", e)
            return ""

# Backward-compatible function
_listener_singleton = None

def listen_command() -> str:
    global _listener_singleton
    if _listener_singleton is None:
        _listener_singleton = AudioListener()
    return _listener_singleton.listen_once()

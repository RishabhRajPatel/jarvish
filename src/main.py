import json, threading, os
from pathlib import Path
from speech_synthesizer import VoiceSynth
from audio_listener import AudioListener
from command_processor import process_command

# Optional modules
USE_WAKE = False
WAKE_EVENT = threading.Event()

try:
    from wake_word import WakeWordEngine
except Exception:
    WakeWordEngine = None

try:
    from vosk_helper import VoskSTT
except Exception:
    VoskSTT = None

CONFIG = Path(__file__).resolve().parent.parent / 'config' / 'settings.json'
DEFAULTS = {
    'use_wake_word': False,
    'wake_keywords': ['jarvis'],

    # Hybrid STT settings
    'use_offline_stt': True,
    'stt_mode': 'auto',  # auto | force_online | force_offline

    'provider_default': 'youtube',
    'voice_speed': 155,
    'voice_volume': 0.8,

    # Vosk defaults (dual-model switch)
    'vosk_model': 'en-in',
    'vosk_models': {
        'hi': 'models/vosk-hi',
        'en-in': 'models/vosk-en-in'
    }
}

def load_settings():
    settings = DEFAULTS.copy()
    if CONFIG.exists():
        try:
            data = json.loads(CONFIG.read_text(encoding='utf-8'))
            settings.update(data)
        except Exception as e:
            print('Settings load error:', e)
    return settings

def main():
    settings = load_settings()
    tts = VoiceSynth(rate=settings.get('voice_speed',155), volume=settings.get('voice_volume',0.8))
    listener = AudioListener()

    def save_settings(current, config_path=CONFIG):
        try:
            config_path.write_text(json.dumps(current, indent=2), encoding='utf-8')
        except Exception as e:
            print('Settings save error:', e)

    # Prepare offline STT
    stt_offline = None

    def load_offline_stt_from_settings():
        nonlocal stt_offline
        if VoskSTT is None:
            print('Offline STT module not available')
            return
        try:
            model_key = settings.get('vosk_model', 'en-in')
            model_map = settings.get('vosk_models', {})
            model_dir = model_map.get(model_key) or str((Path(__file__).resolve().parent.parent / 'models' / 'vosk-model').absolute())
            stt_offline = VoskSTT(model_dir)
            print(f'Offline STT ready: {model_key} -> {model_dir}')
        except Exception as e:
            print('Offline STT init failed:', e)
            stt_offline = None

    def switch_vosk_language(new_key: str):
        new_key = new_key.lower()
        model_path = settings.get('vosk_models', {}).get(new_key)
        if not model_path:
            print(f'No model path configured for {new_key}')
            return False
        settings['vosk_model'] = new_key
        save_settings(settings)
        load_offline_stt_from_settings()
        return stt_offline is not None

    # Initialize offline recognizer if allowed
    if settings.get('use_offline_stt'):
        load_offline_stt_from_settings()

    # Wake word (optional)
    wake_engine = None
    if settings.get('use_wake_word') and WakeWordEngine is not None:
        access_key = os.getenv('PV_ACCESS_KEY','')
        if access_key:
            def on_detect():
                WAKE_EVENT.set()
            wake_engine = WakeWordEngine(access_key, tuple(settings.get('wake_keywords',['jarvis'])))
            if wake_engine.start(on_detect):
                print('Wake-word engine started')
            else:
                print('Wake-word engine failed to start')
        else:
            print('Set PV_ACCESS_KEY env for wake-word')

    print("Voice Assistant Started (say 'stop' to quit)")
    tts.speak('Voice assistant ready. How can I help you?')

    EXIT_WORDS = {'stop','quit','exit','goodbye','bye'}

    while True:
        if settings.get('use_wake_word') and wake_engine is not None:
            print('Awaiting wake word...')
            WAKE_EVENT.wait()
            WAKE_EVENT.clear()

        # Hybrid capture (auto/force modes)
        mode = settings.get('stt_mode', 'auto')
        text = ""

        if mode == 'force_offline' and stt_offline is not None:
            text = stt_offline.listen_once()
        elif mode == 'force_online':
            text = listener.listen_once()
        else:  # auto
            text = listener.listen_once()              # try online first
            if not text and settings.get('use_offline_stt') and stt_offline is not None:
                text = stt_offline.listen_once()      # fallback offline

        if not text:
            tts.speak("Sorry, I didn't get that. Please say again.")
            continue

        if any(w in text for w in EXIT_WORDS):
            tts.speak('Goodbye!')
            break

        response = process_command(text)

        # Handle ACTION tokens (language/mode toggles)
        if isinstance(response, str) and response.startswith('__ACTION_SWITCH_VOSK:'):
            lang = response.split(':', 1)[3]
            ok = switch_vosk_language(lang)
            if ok:
                tts.speak('Switched to Hindi offline recognition' if lang=='hi' else 'Switched to Indian English offline recognition')
            else:
                tts.speak('Model switch failed')
            continue
        elif response == '__ACTION_OFFLINE_ON':
            settings['use_offline_stt'] = True
            save_settings(settings)
            load_offline_stt_from_settings()
            tts.speak('Offline speech mode enabled')
            continue
        elif response == '__ACTION_OFFLINE_OFF':
            settings['use_offline_stt'] = False
            save_settings(settings)
            stt_offline = None
            tts.speak('Offline speech mode disabled')
            continue
        elif response == '__ACTION_MODE_AUTO':
            settings['stt_mode'] = 'auto'
            save_settings(settings)
            tts.speak('Auto speech mode enabled')
            continue
        elif response == '__ACTION_MODE_ONLINE':
            settings['stt_mode'] = 'force_online'
            save_settings(settings)
            tts.speak('Online-only speech mode enabled')
            continue
        elif response == '__ACTION_MODE_OFFLINE':
            settings['stt_mode'] = 'force_offline'
            save_settings(settings)
            if settings.get('use_offline_stt') and stt_offline is None:
                load_offline_stt_from_settings()
            tts.speak('Offline-only speech mode enabled')
            continue

        # Normal speak for regular responses
        tts.speak(response)

    try:
        if wake_engine: wake_engine.stop()
    except Exception:
        pass

if __name__ == '__main__':
    main()

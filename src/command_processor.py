import re
import os
import urllib.parse
from pathlib import Path

from system_controller import (
    open_website, open_app, close_app, lock_screen, shutdown_system,
    restart_system, type_text, press_key, click, scroll, volume_up,
    volume_down, volume_mute, close_browsers, close_current_tab,
    open_settings, open_task_manager, open_file_explorer,
    get_current_time, get_current_date, play_song
)
from nl_normalizer import normalize
from quick_replies import match_quick_reply


def process_command(command: str) -> str:
    # Normalize Hinglish / aliases / fillers
    c = normalize(command)
    if not c:
        return "Sorry, I didn't get that. Please say again."

    # Instant canned answers
    qr = match_quick_reply(c)
    if qr:
        return qr

    # =========================
    # Offline Vosk language switching (Hindi <-> en-IN)
    # =========================
    if any(p in c for p in ['switch to hindi', 'hindi mode', 'hindi speech', 'hindi language']):
        return '__ACTION_SWITCH_VOSK:hi'
    if any(p in c for p in ['switch to english', 'indian english', 'english mode', 'english language']):
        return '__ACTION_SWITCH_VOSK:en-in'

    # =========================
    # Offline toggle (legacy)
    # =========================
    if c in ['offline on', 'enable offline', 'use offline']:
        return '__ACTION_OFFLINE_ON'
    if c in ['offline off', 'disable offline', 'use online']:
        return '__ACTION_OFFLINE_OFF'

    # =========================
    # STT mode control (support both token sets for compatibility)
    # =========================
    if c in ['auto mode', 'stt auto', 'speech auto']:
        # New tokens
        return '__ACTION_MODE_AUTO'
        # Or: return '__ACTION_STT_MODE:auto'
    if c in ['online only', 'force online', 'online mode']:
        return '__ACTION_MODE_ONLINE'
        # Or: return '__ACTION_STT_MODE:force_online'
    if c in ['offline only', 'force offline', 'offline mode']:
        return '__ACTION_MODE_OFFLINE'
        # Or: return '__ACTION_STT_MODE:force_offline'

    # =========================
    # Time / Date
    # =========================
    if 'what time' in c or 'current time' in c or c == 'time' or 'time now' in c:
        return f"Current time is {get_current_time()}"
    if 'what date' in c or 'today date' in c or c == 'date' or 'current date' in c:
        return f"Today's date is {get_current_date()}"

    # =========================
    # Context-like actions
    # =========================
    if 'close that' in c or ('close' in c and 'that' in c):
        close_current_tab()
        return 'Closing current tab'
    if 'open that again' in c or 'open again' in c:
        open_file_explorer()
        return 'Opening again'

    # =========================
    # Websites (open)
    # =========================
    if 'open youtube' in c:
        open_website('https://youtube.com'); return 'Opening YouTube'
    if 'open facebook' in c:
        open_website('https://facebook.com'); return 'Opening Facebook'
    if 'open instagram' in c:
        open_website('https://instagram.com'); return 'Opening Instagram'
    if 'open twitter' in c or 'open x' in c:
        open_website('https://twitter.com'); return 'Opening Twitter'
    if 'open google' in c:
        open_website('https://google.com'); return 'Opening Google'
    if 'open jiosaavn' in c:
        open_website('https://jiosaavn.com'); return 'Opening JioSaavn'
    if 'open microsoft' in c:
        open_website('https://microsoft.com'); return 'Opening Microsoft'
    if 'open netflix' in c:
        open_website('https://netflix.com'); return 'Opening Netflix'
    if 'open spotify' in c:
        open_website('https://open.spotify.com'); return 'Opening Spotify'

    # =========================
    # Websites (close)
    # =========================
    if 'close youtube' in c or 'close facebook' in c or 'close instagram' in c or 'close twitter' in c:
        close_current_tab(); return 'Closing website tab'

    # =========================
    # Browser management
    # =========================
    if 'close social' in c or 'close browser' in c or 'close browsers' in c or 'close all social' in c:
        close_browsers(); return 'Closing browsers'

    # =========================
    # Applications (open)
    # =========================
    if 'open notepad' in c:
        open_app('notepad.exe'); return 'Opening Notepad'
    if 'open calculator' in c:
        open_app('calc.exe'); return 'Opening Calculator'
    if 'open chrome' in c:
        open_app('chrome.exe'); return 'Opening Google Chrome'
    if 'open edge' in c:
        open_app('msedge.exe'); return 'Opening Microsoft Edge'
    if 'open firefox' in c:
        open_app('firefox.exe'); return 'Opening Firefox'
    if 'open paint' in c:
        open_app('mspaint.exe'); return 'Opening Paint'
    if 'open settings' in c or 'open setting' in c:
        open_settings(); return 'Opening Settings'
    if 'open task manager' in c:
        open_task_manager(); return 'Opening Task Manager'
    if 'open file explorer' in c or 'open explorer' in c:
        open_file_explorer(); return 'Opening File Explorer'

    # =========================
    # Applications (close)
    # =========================
    if 'close notepad' in c:
        close_app('notepad'); return 'Closing Notepad'
    if 'close calculator' in c or 'close calc' in c:
        close_app('calculator'); close_app('calc'); return 'Closing Calculator'

    # Close Settings (Windows/macOS/Linux variants)
    if 'close settings' in c or 'close setting' in c:
        # Windows UWP Settings
        close_app('SystemSettings')
        # macOS
        close_app('System Settings')
        close_app('System Preferences')
        # Linux common DEs
        close_app('gnome-control-center')
        close_app('systemsettings5')
        close_app('systemsettings')
        close_app('xfce4-settings-manager')
        return 'Closing Settings'

    if 'close chrome' in c:
        close_app('chrome'); return 'Closing Google Chrome'

    # =========================
    # System operations
    # =========================
    if 'lock screen' in c or 'lock computer' in c or c == 'lock':
        lock_screen(); return 'Locking screen'
    if 'shutdown now' in c or ('shutdown' in c and 'now' in c):
        shutdown_system(); return 'Shutting down'
    if 'restart now' in c or ('restart' in c and 'now' in c) or 'reboot now' in c:
        restart_system(); return 'Restarting'
    if 'shutdown' in c:
        return "Say 'shutdown now' to confirm shutdown"
    if 'restart' in c or 'reboot' in c:
        return "Say 'restart now' to confirm restart"

    # =========================
    # Media (play song/provider)
    # =========================
    if c.startswith('play song') or c.startswith('play music') or c.startswith('play '):
        q = c
        for trig in ('play song', 'play music', 'play'):
            if q.startswith(trig):
                q = q[len(trig):].strip(); break
        provider = None
        if 'spotify' in q: provider = 'spotify'
        elif 'jiosaavn' in q or 'saavn' in q: provider = 'jiosaavn'
        elif 'youtube' in q or 'yt music' in q or 'youtube music' in q: provider = 'youtube'
        return play_song(q, provider)

    if 'pause music' in c or 'resume music' in c or 'stop music' in c or 'playpause' in c:
        press_key('playpause'); return 'Toggling music'
    if 'next song' in c or 'next track' in c:
        press_key('nexttrack'); return 'Next track'
    if 'previous song' in c or 'prev track' in c:
        press_key('prevtrack'); return 'Previous track'

    # =========================
    # Keyboard
    # =========================
    if c.startswith('type '):
        text = c.replace('type ', '', 1).strip()
        if text:
            type_text(text); return f'Typing: {text}'
    if 'type hello' in c:
        type_text('Hello! This message was typed by voice command.'); return 'Typing hello message'
    if 'press enter' in c:
        press_key('enter'); return 'Pressing Enter'
    if 'press space' in c:
        press_key('space'); return 'Pressing Space'
    if 'copy' in c and 'paste' not in c:
        press_key('ctrl', 'c'); return 'Copying selection'
    if 'paste' in c:
        press_key('ctrl', 'v'); return 'Pasting'
    if 'select all' in c:
        press_key('ctrl', 'a'); return 'Selecting all'
    if 'save' in c:
        press_key('ctrl', 's'); return 'Saving'

    # =========================
    # Mouse / Scroll
    # =========================
    if 'double click' in c:
        click(); click(); return 'Double click'
    if 'click' in c:
        click(); return 'Click'
    if 'scroll up' in c:
        scroll(800); return 'Scrolling up'
    if 'scroll down' in c:
        scroll(-800); return 'Scrolling down'

    # =========================
    # Volume (percentage first, then up/down/mute)
    # =========================
    m = re.search(r'volume\s*(\d{1,3})\s*%?', c)
    if m:
        target = max(0, min(100, int(m.group(1))))
        # crude: reset down then step up (assume ~2% per step)
        for _ in range(30):
            volume_down(1)
        steps = int(target / 2)
        for _ in range(steps):
            volume_up(1)
        return f"Volume set near {target}%"

    if 'volume up' in c or 'increase volume' in c:
        volume_up(5); return 'Increasing volume'
    if 'volume down' in c or 'decrease volume' in c:
        volume_down(5); return 'Decreasing volume'
    if 'mute' in c or 'unmute' in c:
        volume_mute(); return 'Toggling mute'

    # =========================
    # Calendar (optional)
    # =========================
    if "what's on my calendar" in c or 'my schedule today' in c:
        try:
            from calendar_helper import list_today_events
            events = list_today_events()
            if not events:
                return 'No events today'
            tops = []
            for ev in events[:3]:
                summary = ev.get('summary', '(no title)')
                tops.append(f"{summary}")
            return ' ; '.join(tops)
        except Exception:
            return 'Calendar not configured'

    # =========================
    # Email (optional)
    # =========================
    if c.startswith('send email to '):
        try:
            m = re.search(r'send email to\s+([^\s]+)\s+about\s+(.+)', c)
            if not m:
                return "Say: send email to alice@example.com about meeting at 5"
            to_email, subject = m.group(1), m.group(2)
            from mail_helper import GraphMailer
            CLIENT_ID = os.getenv('GRAPH_CLIENT_ID', '')
            TENANT_ID = os.getenv('GRAPH_TENANT_ID', '')
            if not CLIENT_ID or not TENANT_ID:
                return 'Email not configured (GRAPH_CLIENT_ID/TENANT_ID missing)'
            ok = GraphMailer(CLIENT_ID, TENANT_ID).send_mail(to_email, subject, subject)
            return 'Email sent' if ok else 'Failed to send email'
        except Exception:
            return 'Email failure (check Graph config)'

    # =========================
    # RAG over local docs (optional)
    # =========================
    if c.startswith('search docs for '):
        try:
            from rag_helper import search
            q = c.replace('search docs for ', '', 1).strip()
            results = search(q)
            if not results:
                return 'No matching documents found'
            path, score, snippet = results[0]
            return f'Top match: {Path(path).name} — {snippet[:120]}...'
        except Exception:
            return 'RAG not available'

    # =========================
    # Biometrics (optional)
    # =========================
    if 'enroll my voice' in c:
        try:
            from biometrics import VoiceID
            v = VoiceID(); v.enroll(); return 'Voice enrolled'
        except Exception:
            return 'Biometrics not available'
    if 'verify my voice' in c:
        try:
            from biometrics import VoiceID
            v = VoiceID(); ok = v.verify(); return 'Verified' if ok else 'Not verified'
        except Exception:
            return 'Biometrics not available'

    # =========================
    # Last-resort: web search fallback for unknown queries
    # =========================
    if len(c.split()) >= 2:
        open_website("https://www.google.com/search?q=" + urllib.parse.quote(c))
        return "Searching the web"

    # Default
    return "Sorry, I don't recognize that command. Try saying 'help'."

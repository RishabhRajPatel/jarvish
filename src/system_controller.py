# system_controller.py (patched)
import os
import platform
import subprocess
import webbrowser
import psutil
from datetime import datetime
import urllib.parse

# Optional GUI automation
try:
    import pyautogui
    _HAS_PYAUTOGUI = True
except Exception:
    _HAS_PYAUTOGUI = False

OS = platform.system()

# ---------- Web / Apps ----------

def open_website(url: str):
    try:
        webbrowser.open(url)
    except Exception:
        pass

def open_app(target: str):
    if target.startswith('http'):
        return open_website(target)
    try:
        if OS == 'Windows':
            os.startfile(target)
        elif OS == 'Darwin':
            try:
                subprocess.Popen(['open', '-a', target])
            except Exception:
                subprocess.Popen(['open', target])
        else:
            try:
                subprocess.Popen(['xdg-open', target])
            except Exception:
                subprocess.Popen([target])
    except Exception:
        pass

def close_app(process_name: str):
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            name = (proc.info.get('name') or '').lower()
            if process_name.lower() in name:
                proc.terminate()
        except Exception:
            continue

def close_browsers():
    for pname in ('chrome','msedge','edge','firefox','brave','opera'):
        close_app(pname)

# ---------- Tabs / Windows ----------

def close_current_tab():
    if not _HAS_PYAUTOGUI:
        return
    try:
        if OS == 'Darwin':
            pyautogui.hotkey('command','w')
        else:
            pyautogui.hotkey('ctrl','w')
    except Exception:
        pass

# ---------- System ----------

def lock_screen():
    try:
        if OS == 'Windows':
            os.system('rundll32.exe user32.dll,LockWorkStation')
        elif OS == 'Darwin':
            subprocess.call(['/System/Library/CoreServices/Menu Extras/User.menu/Contents/Resources/CGSession','-suspend'])
        else:
            for cmd in (['loginctl','lock-session'], ['gnome-screensaver-command','-l'], ['dm-tool','lock']):
                try:
                    subprocess.call(cmd)
                    break
                except Exception:
                    continue
    except Exception:
        pass

def shutdown_system():
    try:
        if OS == 'Windows':
            os.system('shutdown /s /t 5')
        elif OS == 'Darwin':
            os.system("osascript -e 'tell app \"System Events\" to shut down'")
        else:
            os.system('shutdown -h now')
    except Exception:
        pass

def restart_system():
    try:
        if OS == 'Windows':
            os.system('shutdown /r /t 5')
        elif OS == 'Darwin':
            os.system("osascript -e 'tell app \"System Events\" to restart'")
        else:
            os.system('shutdown -r now')
    except Exception:
        pass

def open_settings():
    try:
        if OS == 'Windows':
            open_app('ms-settings:')
        elif OS == 'Darwin':
            subprocess.Popen(['open','/System/Applications/System Settings.app'])
        else:
            for app in ('gnome-control-center','kcmshell5','xfce4-settings-manager'):
                try:
                    subprocess.Popen([app]); break
                except Exception:
                    continue
    except Exception:
        pass

def open_task_manager():
    try:
        if OS == 'Windows':
            open_app('taskmgr.exe')
        elif OS == 'Darwin':
            open_app('Activity Monitor')
        else:
            for app in ('gnome-system-monitor','ksysguard','xfce4-taskmanager'):
                try:
                    subprocess.Popen([app]); break
                except Exception:
                    continue
    except Exception:
        pass

def open_file_explorer():
    try:
        if OS == 'Windows':
            open_app('explorer.exe')
        elif OS == 'Darwin':
            subprocess.Popen(['open','.' ])
        else:
            subprocess.Popen(['xdg-open','.' ])
    except Exception:
        pass

# ---------- Input Automation ----------

def type_text(text: str):
    if not _HAS_PYAUTOGUI:
        return
    try:
        pyautogui.write(text, interval=0.02)
    except Exception:
        pass

def press_key(*keys):
    if not _HAS_PYAUTOGUI:
        return
    try:
        if len(keys)==1:
            pyautogui.press(keys)
        else:
            pyautogui.hotkey(*keys)
    except Exception:
        pass

def click():
    if not _HAS_PYAUTOGUI:
        return
    try:
        pyautogui.click()
    except Exception:
        pass

def scroll(amount: int):
    if not _HAS_PYAUTOGUI:
        return
    try:
        pyautogui.scroll(amount)
    except Exception:
        pass

# ---------- Volume / Media Keys ----------

def volume_up(steps: int = 3):
    if not _HAS_PYAUTOGUI:
        return
    try:
        pyautogui.press('volumeup', presses=max(1, steps))
    except Exception:
        pass

def volume_down(steps: int = 3):
    if not _HAS_PYAUTOGUI:
        return
    try:
        pyautogui.press('volumedown', presses=max(1, steps))
    except Exception:
        pass

def volume_mute():
    if not _HAS_PYAUTOGUI:
        return
    try:
        pyautogui.press('volumemute')
    except Exception:
        pass

# ---------- Utilities ----------

def get_current_time():
    try:
        return datetime.now().strftime('%I:%M %p')
    except Exception:
        return ''

def get_current_date():
    try:
        return datetime.now().strftime('%A, %d %B %Y')
    except Exception:
        return ''

# ---------- Media Playback (YouTube/Spotify/JioSaavn) ----------

def _yt_first_video_url(query: str) -> str | None:
    """Resolve first YouTube video URL using youtube-search-python only; no pytube.
    Returns None on failure so caller can open search page.
    """
    try:
        from youtubesearchpython import VideosSearch
        res = VideosSearch(query, limit=1).result()
        items = res.get('result', [])
        if items:
            item = items
            link = item.get('link')
            if link:
                return link
            vid_id = item.get('id')
            if vid_id:
                return 'https://www.youtube.com/watch?v=' + vid_id
    except Exception as e:
        print('yt search error:', e)
    return None

def play_song(query: str, provider: str | None = None) -> str:
    q = (query or '').strip()
    prov = (provider or '').lower()

    if not prov:
        low = q.lower()
        if 'spotify' in low:
            prov = 'spotify'; q = low.replace('spotify','').strip()
        elif 'jiosaavn' in low or 'saavn' in low:
            prov = 'jiosaavn'; q = low.replace('jiosaavn','').replace('saavn','').strip()
        elif 'youtube' in low or 'youtube music' in low or 'yt music' in low:
            prov = 'youtube'; q = low.replace('youtube music','').replace('yt music','').replace('youtube','').strip()
        else:
            prov = 'youtube'

    if prov == 'spotify':
        url = 'https://open.spotify.com/search/' + urllib.parse.quote(q or '')
        open_website(url)
        return f'Opening Spotify search for {q or "music"}'

    if prov in ('jiosaavn','saavn'):
        url = 'https://www.jiosaavn.com/search/' + urllib.parse.quote(q or '')
        open_website(url)
        return f'Opening JioSaavn search for {q or "music"}'

    # YouTube default
    if q:
        vid_url = _yt_first_video_url(q)
        if vid_url:
            open_website(vid_url)
            return f'Playing {q} on YouTube'
        open_website('https://www.youtube.com/results?search_query=' + urllib.parse.quote(q))
        return f'Searching YouTube for {q}'
    else:
        open_website('https://music.youtube.com/')
        return 'Opening YouTube Music'

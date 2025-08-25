import re
from datetime import datetime

# Common sites/apps you’ll use
SITE_URLS = {
    "youtube": "https://youtube.com",
    "facebook": "https://facebook.com",
    "instagram": "https://instagram.com",
    "twitter": "https://twitter.com",
    "x": "https://twitter.com",
    "google": "https://google.com",
    "netflix": "https://netflix.com",
    "spotify": "https://open.spotify.com",
    "amazon prime": "https://primevideo.com",
    "hotstar": "https://www.hotstar.com",
    "gmail": "https://mail.google.com",
    "whatsapp": "https://web.whatsapp.com",
    "teams": "https://teams.microsoft.com",
    "zoom": "https://zoom.us",
    "linkedin": "https://linkedin.com",
    "snapchat": "https://www.snapchat.com",
    "telegram": "https://web.telegram.org",
    "microsoft": "https://microsoft.com",
    "jiosaavn": "https://jiosaavn.com",
    "amazon": "https://amazon.in",
    "flipkart": "https://flipkart.com",
    "myntra": "https://myntra.com",
    "zomato": "https://zomato.com",
}

# Lightweight context memory
class Context:
    def __init__(self):
        self.last_site = None      # e.g., "youtube"
        self.last_action = None    # e.g., "open_site", "close_tab"

CTX = Context()

# Simple logger (console)
def log(msg: str):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {msg}")

# Normalize and canonicalize commands (Hinglish + filler cleanup + aliases)
def normalize_command(text: str) -> str:
    if not text:
        return ""
    s = text.lower().strip()

    # Common Hindi → English intent words
    replacements = {
        "kholo": "open",
        "khol": "open",
        "chalao": "play",
        "band karo": "close",
        "band kar do": "close",
        "band": "close",
        "band karo na": "close",
        "awaz badha do": "volume up",
        "awaz kam karo": "volume down",
        "mute karo": "mute",
        "setting": "settings",
        "system": "settings",
        "gana": "song",
        "gaana": "song",
        "sangit": "music",
    }
    for k, v in replacements.items():
        s = s.replace(k, v)

    # Aliases/synonyms
    alias = {
        "yt": "youtube",
        "insta": "instagram",
        "ig": "instagram",
        "fb": "facebook",
        "prime": "amazon prime",
        "saavn": "jiosaavn",
        "jio saavn": "jiosaavn",
        "whatsapp web": "whatsapp",
        "x": "twitter",
    }
    for k, v in alias.items():
        s = s.replace(k, v)

    # Remove filler words and single-letter noise like "d", "the", "please", etc.
    fillers = {
        "the", "please", "plz", "kindly", "my", "mera", "meri", "mujhe", "ko",
        "me", "na", "to", "too", "bahut", "zara", "krdo", "kr de", "krdo", "kar do",
        "hai", "ho", "yaha", "waha", "vo", "ye", "that", "this", "a", "an"
    }
    tokens = re.findall(r"[a-z0-9]+", s)
    cleaned = [t for t in tokens if (len(t) > 1 and t not in fillers) or t in {"x"}]
    return " ".join(cleaned)

def extract_site(norm: str) -> str | None:
    # Find any known site name present in normalized text
    for site in sorted(SITE_URLS.keys(), key=len, reverse=True):
        if site in norm:
            return site
    return None

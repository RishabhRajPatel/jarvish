# src/nl_normalizer.py
import re

def normalize(text: str) -> str:
    if not text:
        return ""
    s = text.lower().strip()

    # Hindi → English intent words and common phrases
    repl = {
        "kholo": "open",
        "khol": "open",
        "chalao": "play",
        "band karo": "close",
        "band kar do": "close",
        "band": "close",
        "awaz badha do": "volume up",
        "awaz kam karo": "volume down",
        "mute karo": "mute",
        "gana": "song",
        "gaana": "song",
        "sangit": "music",
        "setting": "settings",

        # Added mappings
        "volume of": "volume",
        "awaz": "volume",
    }
    for k, v in repl.items():
        s = s.replace(k, v)

    # Aliases and shorthand
    alias = {
        "yt": "youtube",
        "insta": "instagram",
        "ig": "instagram",
        "fb": "facebook",
        "prime": "amazon prime",
        "saavn": "jiosaavn",
        "jio saavn": "jiosaavn",
        "yt music": "youtube music",

        # Added aliases
        "wifi": "wi-fi",
    }
    for k, v in alias.items():
        s = s.replace(k, v)

    # Tokenize: keep letters, digits, and hyphen (for wi-fi)
    tokens = re.findall(r"[a-z0-9\-]+", s)

    # Remove fillers/stopwords
    stop = {
        "the","please","plz","kindly","my","mera","meri","mujhe","ko","me","na","to","too",
        "bahut","zara","krdo","kar","karo"
    }
    cleaned = [t for t in tokens if (len(t) > 1 and t not in stop) or t == "x"]

    return " ".join(cleaned)

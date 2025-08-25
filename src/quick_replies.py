
QUICK_REPLIES = {
    "help": "Say things like: open youtube, open settings, play song kesariya, close browser, what time.",
    "how to use": "Speak a command after the beep. Say 'stop' to exit.",
    "what can you do": "I can open sites/apps, control system, type text, play songs, and answer time/date.",
}

def match_quick_reply(text: str) -> str | None:
    t = text.strip()
    for k, v in QUICK_REPLIES.items():
        if k in t:
            return v
    return None

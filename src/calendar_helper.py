
from __future__ import annotations
import datetime as dt
from pathlib import Path

try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
except Exception:
    Credentials = None

SCOPES = ["https://www.googleapis.com/auth/calendar"]

def _get_creds():
    if Credentials is None:
        raise RuntimeError("Google API libraries not installed")
    creds = None
    token = Path("token.json")
    if token.exists():
        creds = Credentials.from_authorized_user_file(str(token), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open(token, "w") as f:
            f.write(creds.to_json())
    return creds

def list_today_events(max_results: int = 10) -> list[dict]:
    creds = _get_creds()
    service = build("calendar", "v3", credentials=creds)
    now = dt.datetime.utcnow().isoformat() + "Z"
    end = (dt.datetime.utcnow() + dt.timedelta(days=1)).isoformat() + "Z"
    events_result = service.events().list(calendarId='primary', timeMin=now,
                                          timeMax=end, maxResults=max_results,
                                          singleEvents=True, orderBy='startTime').execute()
    return events_result.get('items', [])

def create_event(summary: str, start_iso: str, end_iso: str, description: str | None = None) -> str:
    creds = _get_creds()
    service = build("calendar", "v3", credentials=creds)
    event = {
        'summary': summary,
        'start': {'dateTime': start_iso},
        'end': {'dateTime': end_iso},
    }
    if description:
        event['description'] = description
    created = service.events().insert(calendarId='primary', body=event).execute()
    return created.get('htmlLink', '')

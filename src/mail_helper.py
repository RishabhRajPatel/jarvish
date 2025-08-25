
from __future__ import annotations
import requests
import msal

GRAPH_SCOPE = ["Mail.Send"]
GRAPH_ENDPOINT = "https://graph.microsoft.com/v1.0/me/sendMail"

class GraphMailer:
    def __init__(self, client_id: str, tenant_id: str):
        self.client_id = client_id
        self.tenant_id = tenant_id
        self._app = msal.PublicClientApplication(client_id, authority=f"https://login.microsoftonline.com/{tenant_id}")

    def _get_token(self) -> str:
        result = self._app.acquire_token_silent(GRAPH_SCOPE, account=None)
        if not result:
            result = self._app.acquire_token_interactive(scopes=GRAPH_SCOPE)
        if "access_token" not in result:
            raise RuntimeError("Could not acquire token")
        return result["access_token"]

    def send_mail(self, to_email: str, subject: str, body_text: str) -> bool:
        token = self._get_token()
        data = {
            "message": {
                "subject": subject,
                "body": {"contentType": "Text", "content": body_text},
                "toRecipients": [{"emailAddress": {"address": to_email}}],
            },
            "saveToSentItems": True,
        }
        resp = requests.post(GRAPH_ENDPOINT, headers={"Authorization": f"Bearer {token}"}, json=data)
        return 200 <= resp.status_code < 300

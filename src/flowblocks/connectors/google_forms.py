"""Read Google Forms responses with user OAuth."""

import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/forms.responses.readonly"]


def get_forms_service():
    client_file = os.getenv("GOOGLE_OAUTH_CLIENT_FILE", "credentials.json")
    token_file = Path("token.json")
    creds = Credentials.from_authorized_user_file(str(token_file), SCOPES) if token_file.exists() else None
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    if not creds or not creds.valid:
        if not Path(client_file).exists():
            raise FileNotFoundError(f"Missing OAuth client file: {client_file}")
        creds = InstalledAppFlow.from_client_secrets_file(client_file, SCOPES).run_local_server(port=0)
        token_file.write_text(creds.to_json(), encoding="utf-8")
    return build("forms", "v1", credentials=creds, cache_discovery=False)


def list_responses(form_id: str, service=None, page_size: int = 100) -> list[dict]:
    """Fetch every response page; the API allows at most 5000 per page."""
    if not form_id:
        raise ValueError("form_id is required")
    service = service or get_forms_service()
    rows, page_token = [], None
    while True:
        page = service.forms().responses().list(
            formId=form_id, pageSize=min(max(page_size, 1), 5000), pageToken=page_token
        ).execute()
        rows.extend(page.get("responses", []))
        page_token = page.get("nextPageToken")
        if not page_token:
            return rows

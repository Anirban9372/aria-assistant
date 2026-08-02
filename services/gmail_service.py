import asyncio
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from config import TOKEN_FILE, CREDENTIALS_FILE, GOOGLE_SCOPES


def get_credentials():
    """Load and refresh credentials from token.json"""
    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), GOOGLE_SCOPES)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        with open(TOKEN_FILE, 'w') as f:
            f.write(creds.to_json())
    return creds


async def fetch_emails(max_results: int = 5, query: str = "is:unread") -> list[dict]:
    """
    Fetch emails from Gmail.
    query: Gmail search string — same as what you type in Gmail search bar
    """
    creds = get_credentials()

    # run blocking Google API call in a thread — doesn't block the async loop
    loop = asyncio.get_event_loop()
    emails = await loop.run_in_executor(None, _fetch_emails_sync, creds, max_results, query)
    return emails


def _fetch_emails_sync(creds, max_results: int, query: str) -> list[dict]:
    """Synchronous Gmail fetch — runs in thread pool"""
    service = build('gmail', 'v1', credentials=creds)

    # get list of matching message IDs
    result = service.users().messages().list(
        userId='me',
        maxResults=max_results,
        q=query
    ).execute()

    messages = result.get('messages', [])
    emails = []

    for msg in messages:
        # fetch full message
        full_msg = service.users().messages().get(
            userId='me',
            id=msg['id'],
            format='metadata',
            metadataHeaders=['From', 'Subject', 'Date']
        ).execute()

        # extract headers
        headers = {h['name']: h['value'] for h in full_msg['payload']['headers']}
        snippet = full_msg.get('snippet', '')

        emails.append({
            'id':      msg['id'],
            'from':    headers.get('From', 'Unknown'),
            'subject': headers.get('Subject', 'No Subject'),
            'date':    headers.get('Date', ''),
            'snippet': snippet[:200]     # first 200 chars of email body
        })

    return emails


async def summarize_emails(emails: list[dict]) -> str:
    """Format emails into a clean readable summary"""
    if not emails:
        return "No emails found."

    lines = []
    for i, email in enumerate(emails, 1):
        lines.append(
            f"{i}. From: {email['from']}\n"
            f"   Subject: {email['subject']}\n"
            f"   Date: {email['date']}\n"
            f"   Preview: {email['snippet']}\n"
        )

    return "\n".join(lines)

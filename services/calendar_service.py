import asyncio
from datetime import datetime, timezone
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from config import TOKEN_FILE, GOOGLE_SCOPES


def get_credentials():
    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), GOOGLE_SCOPES)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        with open(TOKEN_FILE, 'w') as f:
            f.write(creds.to_json())
    return creds


async def fetch_events(max_results: int = 10) -> list[dict]:
    """Fetch upcoming calendar events"""
    creds = get_credentials()
    loop = asyncio.get_event_loop()
    events = await loop.run_in_executor(None, _fetch_events_sync, creds, max_results)
    return events


def _fetch_events_sync(creds, max_results: int) -> list[dict]:
    service = build('calendar', 'v3', credentials=creds)

    # get events from now onwards
    now = datetime.now(timezone.utc).isoformat()

    result = service.events().list(
        calendarId='primary',
        timeMin=now,
        maxResults=max_results,
        singleEvents=True,
        orderBy='startTime'
    ).execute()

    events = []
    for event in result.get('items', []):
        start = event['start'].get('dateTime', event['start'].get('date', ''))
        end   = event['end'].get('dateTime', event['end'].get('date', ''))

        events.append({
            'id':          event.get('id', ''),
            'title':       event.get('summary', 'Untitled'),
            'start':       start,
            'end':         end,
            'description': event.get('description', ''),
            'location':    event.get('location', ''),
        })

    return events


async def create_event(
    title: str,
    start_time: str,       # format: "2026-08-02T10:00:00"
    end_time: str,         # format: "2026-08-02T11:00:00"
    description: str = "",
    location: str = ""
) -> dict:
    """Create a new calendar event — this is the voice-to-calendar feature"""
    creds = get_credentials()
    loop = asyncio.get_event_loop()
    event = await loop.run_in_executor(
        None, _create_event_sync, creds, title, start_time, end_time, description, location
    )
    return event


def _create_event_sync(creds, title, start_time, end_time, description, location) -> dict:
    service = build('calendar', 'v3', credentials=creds)

    event_body = {
        'summary':     title,
        'description': description,
        'location':    location,
        'start': {
            'dateTime': start_time,
            'timeZone': 'Asia/Kolkata',
        },
        'end': {
            'dateTime': end_time,
            'timeZone': 'Asia/Kolkata',
        },
    }

    created = service.events().insert(
        calendarId='primary',
        body=event_body
    ).execute()

    return {
        'id':    created.get('id'),
        'title': created.get('summary'),
        'start': created['start'].get('dateTime'),
        'link':  created.get('htmlLink')
    }


async def format_events(events: list[dict]) -> str:
    """Format events into readable summary"""
    if not events:
        return "No upcoming events."

    lines = []
    for i, event in enumerate(events, 1):
        lines.append(
            f"{i}. {event['title']}\n"
            f"   Start: {event['start']}\n"
            f"   End:   {event['end']}\n"
            f"   {('📍 ' + event['location']) if event['location'] else ''}\n"
        )

    return "\n".join(lines)

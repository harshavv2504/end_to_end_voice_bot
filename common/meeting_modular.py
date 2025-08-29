from datetime import datetime, timedelta

def generate_meeting_json(appointment, customer):
    """
    Generate meeting data in the required format for modular pipeline integration.
    This function does NOT save to disk, only returns the dict.
    """
    # Parse start time from appointment['date']
    meeting_start = appointment["date"]
    # Calculate end time (+30 minutes, ISO 8601 format)
    start_dt = datetime.fromisoformat(meeting_start)
    meeting_end = (start_dt + timedelta(minutes=30)).isoformat()

    meeting_json = {
        "organizer_name": "IndiVillage",
        "attendees": [
            {
                "email": customer.get("email", ""),
                "name": customer.get("name", "")
            }
        ],
        "meeting_topic": "Project Discussion",
        "meeting_date": meeting_start[:10],
        "meeting_start": meeting_start,
        "meeting_end": meeting_end,
        "meeting_description": "Discuss project milestones",
        "meeting_location": "Zoom"
    }
    return meeting_json

def schedule_meeting_from_json(json_input):
    """
    Use the provided meeting JSON to send emails and create a calendar event via Google APIs.
    This function is adapted for modular pipeline use.
    """
    from email.mime.text import MIMEText
    import base64
    from googleapiclient.discovery import build
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    import os

    GMAIL_SCOPES = ["https://www.googleapis.com/auth/gmail.send"]
    CALENDAR_SCOPES = ["https://www.googleapis.com/auth/calendar"]

    def get_gmail_service():
        creds = None
        if os.path.exists("common/token_gmail.json"):
            creds = Credentials.from_authorized_user_file("common/token_gmail.json", GMAIL_SCOPES)
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file("common/credentials.json", GMAIL_SCOPES)
                creds = flow.run_local_server(port=0)
            with open("common/token_gmail.json", "w") as token:
                token.write(creds.to_json())
        return build("gmail", "v1", credentials=creds)

    def get_calendar_service():
        creds = None
        if os.path.exists("common/token_calendar.json"):
            creds = Credentials.from_authorized_user_file("common/token_calendar.json", CALENDAR_SCOPES)
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file("common/credentials.json", CALENDAR_SCOPES)
                creds = flow.run_local_server(port=0)
            with open("common/token_calendar.json", "w") as token:
                token.write(creds.to_json())
        return build("calendar", "v3", credentials=creds)

    organizer_name = json_input["organizer_name"]
    attendees = json_input["attendees"]
    meeting_topic = json_input["meeting_topic"]
    meeting_date = json_input["meeting_date"]
    meeting_start = json_input["meeting_start"]
    meeting_end = json_input["meeting_end"]
    meeting_description = json_input["meeting_description"]
    meeting_location = json_input["meeting_location"]

    gmail_service = get_gmail_service()
    calendar_service = get_calendar_service()

    # --- Send personalized emails ---
    for attendee in attendees:
        email = attendee["email"]
        name = attendee.get("name", "there")
        subject = f"Meeting Confirmation: {meeting_topic} on {meeting_date}"
        body_text = f"""Hi {name},

This is to confirm your meeting scheduled as below:

Topic: {meeting_topic}
Date: {meeting_date}
Time: {meeting_start[-8:]} - {meeting_end[-8:]}
Location: {meeting_location}

Looking forward to speaking with you.

Best regards,
{organizer_name}
"""
        message = MIMEText(body_text)
        message["to"] = email
        message["subject"] = subject
        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
        message_body = {"raw": raw}
        sent = gmail_service.users().messages().send(userId="me", body=message_body).execute()
        print(f"Email sent to {email}! ID:", sent["id"])

    # --- Create calendar event ---
    event = {
        'summary': meeting_topic,
        'description': meeting_description,
        'location': meeting_location,
        'start': {'dateTime': meeting_start, 'timeZone': 'Asia/Kolkata'},
        'end': {'dateTime': meeting_end, 'timeZone': 'Asia/Kolkata'},
        'attendees': [{'email': attendee["email"]} for attendee in attendees],
        'reminders': {'useDefault': True},
    }
    created_event = calendar_service.events().insert(calendarId='primary', body=event, sendUpdates='all').execute()
    print("Calendar event created:", created_event.get('htmlLink'))
import asyncio
from common.business_logic import create_customer

# Example: Call create_customer and ensure persistence in mock_data
def create_and_persist_customer(name, phone, email):
    async def _create():
        result = await create_customer(name, phone, email)
        print("Created customer:", result)
    asyncio.run(_create())
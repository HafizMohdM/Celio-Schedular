import os
import re
import uuid
import datetime
import sys
from dateutil import parser

# --- Google API Libraries ---
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
except ImportError:
    print("FATAL ERROR: Required Google API libraries not installed.")
    print("Please run: pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib python-dateutil")
    # sys.exit(1) # Don't exit in a module

# =========================================================
# 2. State Management and Data Definitions
# =========================================================

# Conversation States
STATE_START = 0
STATE_COLLECTING_NAME = 1
STATE_COLLECTING_EMAIL = 2
STATE_COLLECTING_ATTENDEES = 3
STATE_COLLECTING_DATETIME = 4
STATE_COLLECTING_SUMMARY = 5
STATE_CONFIRMATION = 6
STATE_DONE = 7

# API Constants
SCOPES = ['https://www.googleapis.com/auth/calendar.events']
TOKEN_FILE = 'token.json'
CREDENTIALS_FILE = 'credentials.json'

# =========================================================
# 3. Core Chatbot Logic Functions (The Brain)
# =========================================================

def get_initial_message():
    return "👋 Hello! I am Celio, your meeting scheduler bot. What is the **name** of the person scheduling the meeting?"

def get_next_question(state, user_data):
    """Maps the current state to the question the bot should ask."""
    if state == STATE_COLLECTING_NAME:
        return "What is the **name** of the person scheduling the meeting?"
    elif state == STATE_COLLECTING_EMAIL:
        return f"Great, {user_data.get('name', 'there')}. What is your **email address**?"
    elif state == STATE_COLLECTING_ATTENDEES:
        return "How many **total members** (including yourself) will be attending this meeting? (Enter a number)"
    elif state == STATE_COLLECTING_DATETIME:
        return "What is the **date and time** for the meeting? (e.g., 'tomorrow at 3 PM', '2026-01-15 10:00')"
    elif state == STATE_COLLECTING_SUMMARY:
        return "What is a brief **summary/title** for the meeting?"
    elif state == STATE_CONFIRMATION:
        # Display collected data for confirmation
        data_summary = (
            "--- Confirmation ---\n"
            f"Name: {user_data.get('name')}\n"
            f"Email: {user_data.get('email')}\n"
            f"Attendees: {user_data.get('attendees_count')}\n"
            f"Time: {user_data.get('date_time').strftime('%Y-%m-%d %H:%M')}\n"
            f"Summary: {user_data.get('summary')}\n"
            "--------------------\n"
            "Should I create the Google Calendar event now? (yes/no)"
        )
        return data_summary
    return "Thank you! Conversation done."

def validate_and_update_data(state, user_input, user_data):
    """Validates user input and updates the user_data dictionary. Returns (success, error_message, new_state)."""
    user_input = user_input.strip()

    if state == STATE_COLLECTING_NAME:
        if len(user_input) > 2 and user_input.replace(' ', '').isalpha():
            user_data['name'] = user_input
            return True, None, STATE_COLLECTING_EMAIL
        else:
            return False, "❌ Please provide a valid name (letters only, > 2 chars).", state

    elif state == STATE_COLLECTING_EMAIL:
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if re.match(email_pattern, user_input):
            user_data['email'] = user_input
            return True, None, STATE_COLLECTING_ATTENDEES
        else:
            return False, "❌ Invalid email format. Please try again.", state

    elif state == STATE_COLLECTING_ATTENDEES:
        try:
            count = int(user_input)
            if count >= 1:
                user_data['attendees_count'] = count
                return True, None, STATE_COLLECTING_DATETIME
            else:
                return False, "❌ Please enter a number greater than 0.", state
        except ValueError:
            return False, "❌ Please enter a valid number.", state

    elif state == STATE_COLLECTING_DATETIME:
        try:
            dt_object = parser.parse(user_input)
            if dt_object < datetime.datetime.now():
                return False, "❌ The date/time cannot be in the past.", state
            
            user_data['date_time'] = dt_object
            return True, None, STATE_COLLECTING_SUMMARY
        except parser.ParserError:
            return False, "❌ Sorry, I couldn't understand that date/time. Try formats like 'tomorrow 4 PM' or '2026-01-01 10:00'.", state

    elif state == STATE_COLLECTING_SUMMARY:
        if len(user_input) > 5:
            user_data['summary'] = user_input
            return True, None, STATE_CONFIRMATION
        else:
            return False, "❌ Please provide a longer description/summary for the meeting.", state

    return False, "Unknown state", state

# =========================================================
# 4. Google API Functions (The Action)
# =========================================================

def authenticate_google_calendar():
    """Handles Google API OAuth 2.0 flow and token storage."""
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDENTIALS_FILE):
                raise FileNotFoundError(f"'{CREDENTIALS_FILE}' not found.")
            
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(TOKEN_FILE, 'w') as token:
            token.write(creds.to_json())

    return creds

def create_google_calendar_event(meeting_data):
    """Creates a Google Calendar event using the collected meeting data."""
    try:
        creds = authenticate_google_calendar()
        service = build('calendar', 'v3', credentials=creds)

        start_time = meeting_data['date_time']
        end_time = start_time + datetime.timedelta(minutes=30)

        event = {
            'summary': meeting_data['summary'],
            'description': f"Scheduled by: {meeting_data['name']}. Attendees: {meeting_data['attendees_count']}.",
            'start': {
                'dateTime': start_time.isoformat(),
                'timeZone': 'Asia/Kolkata',
            },
            'end': {
                'dateTime': end_time.isoformat(),
                'timeZone': 'Asia/Kolkata',
            },
            'attendees': [{'email': meeting_data['email']}],
            'conferenceData': {
                'createRequest': {
                    'requestId': f"meeting-bot-{uuid.uuid4()}",
                    'conferenceSolutionKey': {'type': 'hangoutsMeet'}
                }
            },
            'sendUpdates': 'all',
        }

        event = service.events().insert(
            calendarId='primary',
            body=event,
            conferenceDataVersion=1
        ).execute()

        return event.get('htmlLink')

    except Exception as e:
        print(f"An error occurred during event creation: {e}")
        # Log error to file
        try:
            with open("error_log.txt", "a", encoding="utf-8") as f:
                f.write(f"Error: {e}\n")
        except:
            pass
        return None

def process_message(state, user_data, user_input):
    """
    Main entry point for processing a message.
    Returns: (response_text, new_state, user_data)
    """
    if state == STATE_START:
        # Should not really happen if initialized correctly, but handle it
        return get_initial_message(), STATE_COLLECTING_NAME, user_data

    if state == STATE_CONFIRMATION:
        if user_input.lower() in ['yes', 'y', 'confirm']:
            event_link = create_google_calendar_event(user_data)
            if event_link:
                return f"✅ Success! Your meeting has been scheduled.\n🔗 Google Calendar Link: {event_link}", STATE_DONE, user_data
            else:
                return "❌ Failed to create event. Check API logs.", STATE_DONE, user_data
        else:
            return "Conversation ended. Nothing was scheduled.", STATE_DONE, user_data
    
    if state == STATE_DONE:
        return "The conversation is finished. Refresh to start over.", STATE_DONE, user_data

    # Validate input for current state
    success, error_msg, next_state = validate_and_update_data(state, user_input, user_data)
    
    if success:
        # If valid, move to next state and get its question
        response = get_next_question(next_state, user_data)
        return response, next_state, user_data
    else:
        # If invalid, return error and keep same state
        return error_msg, state, user_data
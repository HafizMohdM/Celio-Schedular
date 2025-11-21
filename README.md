# Celio - Premium Meeting Scheduler Bot

Celio is a modern, AI-powered chatbot that helps you schedule meetings directly to your Google Calendar. It features a premium, glassmorphism-styled web interface and a robust Python backend.

## 🌟 Features

*   **Interactive Chat Interface**: A beautiful, responsive web UI with dark mode and smooth animations.
*   **Google Calendar Integration**: Automatically creates events in your Google Calendar.
*   **Smart Parsing**: Understands natural language for dates and times (e.g., "tomorrow at 3 PM").
*   **Email Notifications**: Sends invites to attendees automatically.
*   **Validation**: Ensures valid names, emails, and future dates are provided.

## 🛠️ Tech Stack

*   **Backend**: Python, Flask
*   **Frontend**: HTML5, CSS3, Vanilla JavaScript
*   **APIs**: Google Calendar API, Google OAuth2

## 🚀 Setup & Installation

### 1. Prerequisites
*   Python 3.8 or higher
*   A Google Cloud Project with the **Google Calendar API** enabled.
*   `credentials.json` file from your Google Cloud Console (OAuth 2.0 Client ID).

### 2. Installation

1.  **Clone the repository** (or download the files).
2.  **Install dependencies**:
    ```bash
    pip install flask google-api-python-client google-auth-httplib2 google-auth-oauthlib python-dateutil
    ```
3.  **Setup Credentials**:
    *   Place your `credentials.json` file in the root directory of the project.

### 3. Running the Application

1.  Start the Flask server:
    ```bash
    python app.py
    ```
2.  Open your browser and navigate to:
    ```
    http://127.0.0.1:5000
    ```

## 📝 Usage Guide

1.  **Start Chat**: The bot will greet you.
2.  **Provide Details**: Follow the prompts to enter:
    *   Your Name
    *   Your Email
    *   Number of Attendees
    *   Date & Time (e.g., "Next Friday at 2pm")
    *   Meeting Summary
3.  **Confirm**: Type "yes" to confirm the details.
4.  **Success**: The bot will provide a link to the created Google Calendar event.

## 📂 Project Structure

*   `app.py`: Main Flask application entry point.
*   `meeting_bot.py`: Core logic for state management and Google API interactions.
*   `templates/index.html`: The chat interface HTML.
*   `static/style.css`: Premium styling and animations.
*   `static/script.js`: Frontend logic for chat handling.
*   `token.json`: Stores your user session token (auto-generated).
*   `credentials.json`: Your Google API credentials.

---
*Built with ❤️ by Celio Team*

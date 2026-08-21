# Personal Productivity Assistant

An AI-powered personal productivity assistant built using Google Gemini, Google ADK, FastAPI, Google Sheets, and Google Cloud Run.

## Live Demo

https://productivity-agent-125088700514.asia-south1.run.app

## Overview

The Personal Productivity Assistant allows users to manage everyday tasks using natural language.

The Gemini-powered ADK agent understands user requests, extracts task information, interacts with Google Sheets, and provides productivity insights.

## Architecture

User → Web Chat Interface → FastAPI → Google ADK → Gemini / Vertex AI → Google Sheets → TASKS

## Technologies

- Google Gemini
- Google Agent Development Kit (ADK)
- Vertex AI
- FastAPI
- Python
- Google Sheets API
- Google Cloud Run
- Google Cloud Build
- Artifact Registry
- Google Cloud IAM

## Key Features

- Natural-language task management
- Add tasks through conversation
- View pending tasks
- Task prioritization
- Task categorization
- Due-date tracking
- Task status tracking
- Productivity insights
- Google Sheets storage
- Human-in-the-loop confirmation
- Serverless Cloud Run deployment

## Task Structure

Tasks are stored in a Google Sheets tab named TASKS.

| Task | Priority | Category | Status | Due_Date | Date_Added |
|---|---|---|---|---|---|
| Finish my project report | High | Project | Pending | 2026-08-22 | 2026-08-21 |

## Human-in-the-Loop

The assistant asks for confirmation before modifying task data.

1. User submits a request.
2. Gemini interprets the request.
3. The agent extracts task information.
4. The agent asks for confirmation.
5. User approves the change.
6. The agent updates Google Sheets.
7. The agent confirms the change.

## Example

User:

    Add "Finish my project report", high priority, category Project, due tomorrow.

Agent:

    Do you approve of adding this task to your spreadsheet?

User:

    Yes, add it.

Agent:

    Task added successfully.

## Project Structure

    personal-productivity-assistant/
    ├── main.py
    ├── requirements.txt
    ├── Dockerfile
    ├── .gitignore
    └── README.md

## Environment Variables

    GOOGLE_GENAI_USE_VERTEXAI=1
    GOOGLE_CLOUD_PROJECT=<YOUR_PROJECT_ID>
    GOOGLE_CLOUD_LOCATION=global
    SPREADSHEET_ID=<YOUR_SPREADSHEET_ID>

Sensitive credentials are not stored in this repository.

## Run Locally

    pip install -r requirements.txt

    uvicorn main:app --host 0.0.0.0 --port 8080

Open:

    http://localhost:8080

## Google Cloud

Cloud Run hosts the application.

Vertex AI provides access to Gemini.

Google Sheets API stores the productivity tasks.

Cloud Build and Artifact Registry support container deployment.

IAM Service Account provides controlled access to Google Cloud resources.

## Future Enhancements

- Google Calendar integration
- Gmail integration
- Recurring tasks
- Automatic overdue detection
- Daily productivity summaries
- Reminder notifications
- Weekly productivity reports
- Voice interaction
- User authentication
- Intelligent priority scoring

## Author

Sinchana C S

GitHub: https://github.com/sinchanacs24

## Project Repository

https://github.com/sinchanacs24/personal-productivity-assistant

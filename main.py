import os
from datetime import date
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from google.adk.agents import LlmAgent as Agent
from google.adk.tools import FunctionTool
from google.adk.apps import App
from google.adk import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types


SPREADSHEET_ID = os.environ.get("SPREADSHEET_ID")


def get_sheets_service():
    """Initialize Google Sheets API client."""
    from google.auth import default
    from googleapiclient.discovery import build

    credentials, _ = default(
        scopes=[
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/cloud-platform",
        ]
    )

    return build("sheets", "v4", credentials=credentials)


def read_spreadsheet_values(
    spreadsheet_id: str,
    range_name: str
) -> str:
    """Read values from a Google Spreadsheet."""
    try:
        service = get_sheets_service()

        result = (
            service.spreadsheets()
            .values()
            .get(
                spreadsheetId=spreadsheet_id,
                range=range_name
            )
            .execute()
        )

        rows = result.get("values", [])

        if not rows:
            return "No data found."

        return str(rows)

    except Exception as e:
        return f"Read Error: {str(e)}"


def update_spreadsheet_values(
    spreadsheet_id: str,
    range_name: str,
    values: List[List[str]]
) -> str:
    """Update cells in a Google Spreadsheet."""
    try:
        service = get_sheets_service()

        result = (
            service.spreadsheets()
            .values()
            .update(
                spreadsheetId=spreadsheet_id,
                range=range_name,
                valueInputOption="USER_ENTERED",
                body={"values": values},
            )
            .execute()
        )

        return (
            f"Successfully updated "
            f"{result.get('updatedCells')} cells "
            f"in {range_name}."
        )

    except Exception as e:
        return f"Write Error: {str(e)}"


def create_spreadsheet_tab(
    spreadsheet_id: str,
    tab_name: str
) -> str:
    """Create a spreadsheet tab if it doesn't already exist."""
    try:
        service = get_sheets_service()

        spreadsheet = (
            service.spreadsheets()
            .get(spreadsheetId=spreadsheet_id)
            .execute()
        )

        for sheet in spreadsheet.get("sheets", []):
            title = sheet.get("properties", {}).get("title")

            if title == tab_name:
                return f"Sheet tab '{tab_name}' already exists."

        body = {
            "requests": [
                {
                    "addSheet": {
                        "properties": {
                            "title": tab_name
                        }
                    }
                }
            ]
        }

        service.spreadsheets().batchUpdate(
            spreadsheetId=spreadsheet_id,
            body=body
        ).execute()

        return f"Successfully created sheet tab '{tab_name}'."

    except Exception as e:
        return f"Error creating sheet tab: {str(e)}"


def get_today() -> str:
    """Return today's date."""
    return date.today().isoformat()


# ============================================================
# ADK PERSONAL PRODUCTIVITY AGENT
# ============================================================

root_agent = Agent(
    name="personal_productivity_assistant",

    description=(
        "An AI personal productivity assistant that manages "
        "tasks and schedules using Google Sheets."
    ),

    model=os.environ.get(
        "GEMINI_MODEL",
        "gemini-3.1-flash-lite"
    ),

    instruction=(
        f"You are a helpful Personal Productivity Assistant.\n\n"

        f"The Google Spreadsheet ID you manage is: "
        f'"{SPREADSHEET_ID}".\n\n'

        "Your responsibilities:\n"

        "1. TASK MANAGEMENT\n"
        "- Help the user create, view, update, and organize tasks.\n"
        "- Tasks should contain: Task, Priority, Category, "
        "Status, Due_Date, and Date_Added.\n"

        "2. NATURAL LANGUAGE\n"
        "- Understand requests such as:\n"
        "  'Add finish my project report with high priority.'\n"
        "  'Show my pending tasks.'\n"
        "  'What do I need to complete today?'\n"
        "  'Mark my DBMS assignment as completed.'\n"

        "3. SPREADSHEET\n"
        f"- Use spreadsheet ID '{SPREADSHEET_ID}'.\n"
        "- Store tasks in a sheet tab named 'TASKS'.\n"
        "- If TASKS does not exist, create it using "
        "create_spreadsheet_tab.\n"

        "4. TASK TABLE\n"
        "The TASKS sheet should use these headers:\n"
        "Task | Priority | Category | Status | Due_Date | Date_Added\n"

        "5. SAFETY / CONFIRMATION\n"
        "- Before modifying the spreadsheet, explain what you "
        "intend to change.\n"
        "- Ask the user for confirmation before adding, updating, "
        "or deleting tasks.\n"
        "- Do not modify spreadsheet data without explicit approval.\n"

        "6. READING DATA\n"
        "- Use read_spreadsheet_values to inspect existing tasks.\n"
        "- Never invent existing tasks.\n"

        "7. WRITING DATA\n"
        "- After explicit approval, use update_spreadsheet_values "
        "to write the approved task changes.\n"
        "- Always tell the user exactly what was changed.\n"

        "8. PRODUCTIVITY ADVICE\n"
        "- If the user has many tasks, summarize them clearly.\n"
        "- Highlight urgent and overdue tasks.\n"
        "- Suggest prioritization when useful.\n"
        "- Keep responses concise and actionable.\n"

        f"Today's date is {get_today()}."
    ),

    tools=[
        FunctionTool(func=read_spreadsheet_values),
        FunctionTool(func=update_spreadsheet_values),
        FunctionTool(func=create_spreadsheet_tab),
    ],
)


adk_app = App(
    name="personal_productivity_app",
    root_agent=root_agent
)

runner = Runner(
    app=adk_app,
    session_service=InMemorySessionService(),
    auto_create_session=True
)


# ============================================================
# FASTAPI
# ============================================================

app = FastAPI(
    title="Personal Productivity Assistant"
)


class UserPrompt(BaseModel):
    prompt: str


@app.post("/chat")
def chat_with_agent(payload: UserPrompt):
    """Chat with the productivity assistant."""

    try:
        events = runner.run(
            user_id="local_user",
            session_id="local_session",
            new_message=types.Content(
                parts=[
                    types.Part(text=payload.prompt)
                ]
            ),
        )

        final_response = "".join(
            part.text
            for event in events
            if event.content and event.content.parts
            for part in event.content.parts
            if part.text
        )

        return {
            "status": "success",
            "response": final_response.strip()
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Agent loop failed: {str(e)}"
        )


@app.get("/", response_class=HTMLResponse)
async def home():

    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Personal Productivity Assistant</title>

        <style>
            body {
                margin: 0;
                height: 100vh;
                font-family: Arial, sans-serif;
                background: #f5f7fb;
                display: flex;
                flex-direction: column;
            }

            header {
                background: #1a73e8;
                color: white;
                padding: 18px 25px;
                font-size: 22px;
                font-weight: bold;
            }

            #chat {
                flex: 1;
                padding: 25px;
                overflow-y: auto;
            }

            .message {
                padding: 12px 16px;
                margin-bottom: 12px;
                border-radius: 10px;
                max-width: 75%;
                line-height: 1.5;
            }

            .user {
                background: #dbeafe;
                margin-left: auto;
            }

            .agent {
                background: white;
                border: 1px solid #ddd;
            }

            #input-area {
                display: flex;
                padding: 15px;
                background: white;
                border-top: 1px solid #ddd;
            }

            #input {
                flex: 1;
                padding: 13px;
                border: 1px solid #ccc;
                border-radius: 8px;
                font-size: 16px;
            }

            button {
                margin-left: 10px;
                padding: 12px 25px;
                border: none;
                border-radius: 8px;
                background: #1a73e8;
                color: white;
                font-weight: bold;
                cursor: pointer;
            }

            button:hover {
                background: #1557b0;
            }
        </style>
    </head>

    <body>

        <header>
            🧠 Personal Productivity Assistant
        </header>

        <div id="chat"></div>

        <div id="input-area">
            <input
                id="input"
                placeholder="Ask me to manage your tasks..."
                onkeypress="if(event.key === 'Enter') sendMessage()"
            />

            <button onclick="sendMessage()">
                Send
            </button>
        </div>

        <script>

            const chat = document.getElementById("chat");

            function addMessage(text, type) {

                const div = document.createElement("div");

                div.className = "message " + type;

                div.textContent = text;

                chat.appendChild(div);

                chat.scrollTop = chat.scrollHeight;
            }

            async function sendMessage() {

                const input =
                    document.getElementById("input");

                const text = input.value.trim();

                if (!text) return;

                addMessage(text, "user");

                input.value = "";

                addMessage(
                    "Thinking...",
                    "agent"
                );

                try {

                    const response =
                        await fetch("/chat", {

                            method: "POST",

                            headers: {
                                "Content-Type":
                                    "application/json"
                            },

                            body: JSON.stringify({
                                prompt: text
                            })
                        });

                    const data =
                        await response.json();

                    chat.lastChild.remove();

                    addMessage(
                        data.response ||
                        "No response received.",
                        "agent"
                    );

                } catch (error) {

                    chat.lastChild.remove();

                    addMessage(
                        "Error connecting to the assistant.",
                        "agent"
                    );
                }
            }

        </script>

    </body>
    </html>
    """


if __name__ == "__main__":
    import uvicorn

    port_val = int(
        os.environ.get("PORT", 8080)
    )

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port_val
    )

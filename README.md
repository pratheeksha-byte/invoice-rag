# Meet2Work

Turn what was said in a meeting into what gets done.

Meet2Work starts a Google Meet, records and transcribes it, extracts the action items with an LLM, and, once a person approves them, saves the tasks, adds them to Google Calendar and emails them. Past meetings are searchable with retrieval-augmented question answering.

> **Live demo: https://YOUR-APP-NAME.onrender.com** (password protected)
> Source: <https://github.com/pratheeksha-byte/Meet2Work>

<!-- Add screenshots here: on GitHub click the pencil to edit this file, then drag each image into the editor and GitHub inserts the line for you. Good shots: 1) recording and the transcript, 2) the task approval list. -->

## Project brief

- **Problem:** After a meeting, someone has to replay it or re-read notes, work out who agreed to what by when, and create reminders by hand. Commitments get lost.
- **Input:** A live Google Meet recorded in the browser, or a pasted transcript.
- **Success criteria:** Correct tasks with the right owner and due date; nothing saved, emailed or scheduled without a person approving it; answers about past meetings cite the meeting date and say so when the answer is not in the saved meetings.

## Features

- **Start a Meet** creates a Google Meet link through the Google Calendar API.
- **Record meeting** captures the Meet tab audio and your microphone in the browser, with no bot joining the call.
- **Auto transcription** sends the recording to Gemini in 5-minute chunks and returns speaker-labelled text, using your team's names where it can tell who is speaking.
- **Task extraction** finds the commitments, owners and due dates in the transcript. Ideas nobody committed to are ignored.
- **Human approval** means nothing is saved, emailed or scheduled until a person reviews, edits and ticks the tasks.
- **Calendar and email** add approved tasks as Google Calendar events and email them with an `.ics` attachment. If Calendar fails, a downloadable `.ics` file is offered instead.
- **Ask past meetings** answers questions from saved meetings, with dates cited, using retrieval-augmented generation.

## How it works

```
Browser (React)                       FastAPI server
  Start a Meet ───────────────────▶  /api/meet        ─▶ Google Calendar API (Meet link)
  Record tab + mic (WAV chunks) ──▶  /api/transcribe  ─▶ Gemini (audio to text)
  Transcript ─────────────────────▶  /api/extract     ─▶ LangGraph: extract ─▶ index in Chroma
  Review and approve ─────────────▶  /api/execute     ─▶ SQLite, SMTP email, Google Calendar
  Question ───────────────────────▶  /api/ask         ─▶ LangGraph: retrieve (Chroma) ─▶ answer
```

Model output is never trusted directly. Unknown owners become "Unassigned", and invalid dates are blanked before anything is stored.

## Tech stack

| Layer | Tools |
|---|---|
| Frontend | React 18 (single page, no build step) |
| Backend | [FastAPI](https://fastapi.tiangolo.com), Uvicorn |
| Orchestration | [LangGraph](https://langchain-ai.github.io/langgraph/) |
| Retrieval | [Chroma](https://www.trychroma.com) vector store |
| LLM and audio | [Gemini API](https://ai.google.dev/gemini-api/docs) through its [OpenAI-compatible endpoint](https://ai.google.dev/gemini-api/docs/openai) |
| Scheduling | [Google Calendar API](https://developers.google.com/calendar/api) |
| Storage | SQLite (tasks and logs) |
| Hosting | [Render](https://render.com/docs) |

## Run locally

Requires Python 3.11 or 3.12.

**Windows:** double-click `run.bat`. The first run needs internet and takes longer.

**macOS or Linux:**
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then fill it in
uvicorn server:app --host 127.0.0.1 --port 8000
```
Open <http://127.0.0.1:8000>.

### Configuration (`.env`)

| Variable | Required | Purpose |
|---|---|---|
| `LLM_API_KEY` | Yes | Gemini API key |
| `LLM_MODEL` | Yes | Model used for extraction, answers and transcription |
| `LLM_BASE_URL` | For Gemini | `https://generativelanguage.googleapis.com/v1beta/openai/` |
| `SMTP_USER`, `SMTP_PASSWORD` | For email | Gmail address and a Gmail **app password** (not your login password) |
| `SMTP_HOST` | No | Defaults to `smtp.gmail.com` |
| `TIMEZONE` | No | Calendar time zone, default `Asia/Kolkata` |
| `TEAM_EMAILS` | No | `Meena:meena@example.com,Ravi:ravi@example.com` to invite owners to their events |
| `APP_PASSWORD` | Deployed only | Turns on a password prompt for the whole app |
| `DATA_DIR` | Deployed only | Folder for the database and Chroma, for example a persistent disk |

### Google Calendar and Meet setup

1. In Google Cloud Console, enable the **Google Calendar API** and create an **OAuth client ID** of type Desktop app.
2. Download it as `credentials.json` into the project folder.
3. On first use, click **Start a Meet** and sign in. This creates `token.json`.

## Deploy on Render

1. Push the code to GitHub. Never commit `.env`, `token.json`, `credentials.json`, `meet2work.db` or `chroma/`.
2. Create a **Web Service** from the repo.
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn server:app --host 0.0.0.0 --port $PORT`
   - Health check path: `/health`
3. Add the environment variables above, plus `PYTHON_VERSION=3.12` and `APP_PASSWORD`.
4. Add `credentials.json` and `token.json` as **Secret Files**. Generate `token.json` on your own computer first.
5. Optional: attach a persistent disk at `/var/data` and set `DATA_DIR=/var/data` so tasks and meeting memory survive restarts.

## Accuracy evaluation

`eval.py` runs the extractor on the labelled meetings in `eval_data.json` and compares the result with the expected tasks.

```bash
python eval.py          # Windows: .venv\Scripts\python eval.py
```

| Metric | Result |
|---|---|
| Tasks found (recall) | TBD / TBD |
| Extracted tasks that were correct (precision) | TBD / TBD |
| Correct owners | TBD / TBD |
| Correct due dates | TBD / TBD |

Results come from the labelled meetings in `eval_data.json` with the model set in `LLM_MODEL`. Rerun after changing the model or the prompt in `core.py`.

## Project structure

```
server.py        FastAPI routes, password check
core.py          clients, database, extraction prompt, output cleaning
graphs.py        LangGraph pipelines and the Chroma index
transcribe.py    audio to text
gcal.py          Google Calendar events and Meet links
actions.py       email and .ics generation
eval.py          accuracy check
static/index.html  the web app
```

## Limitations and privacy

- Tab-audio recording works in Chrome and Edge on desktop only, over HTTPS or localhost. You must pick the Meet tab and tick **Also share tab audio**.
- Tell everyone in the meeting before you record.
- Only audio played in the shared tab plus your microphone is captured, so participants you cannot hear are not transcribed.
- Meet links are created on the connected Google account's calendar.
- The audio and transcripts are sent to Google's Gemini API for processing.

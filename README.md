# SmileCare Dental AI Receptionist

FastAPI backend for a dental appointment booking voice agent. Sits behind [VAPI](https://vapi.ai) as the Server URL and handles booking, SMS, calendar, logging, and admin reporting.

## Core features

| # | Feature | Implementation |
|---|---------|----------------|
| 1 | **Webhook intake** | `POST /api/v1/vapi/webhook` + `POST /api/v1/vapi/simulate/webhook` |
| 2 | **Multi-turn conversation state** | `ConversationService` state machine persisted per call ID in Firestore |
| 3 | **Real calendar booking** | Google Calendar API via service account |
| 4 | **SMS confirmation** | Twilio after booking is confirmed |
| 5 | **Conversation logging** | Firestore: sessions, messages, state history, bookings |
| 6 | **Admin REST API** | Bookings and conversation history per session |

### Conversation flow

```
ASK_NAME → ASK_SERVICE → ASK_DATE → ASK_TIME → CONFIRM → BOOKED
```

## API routes

### VAPI (webhook intake)

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/vapi/webhook` | Production VAPI Server URL |
| POST | `/api/v1/vapi/simulate/webhook` | Simulate VAPI webhook payloads locally |

### Admin (header: `X-Admin-API-Key`)

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/admin/bookings` | List all bookings |
| GET | `/api/v1/admin/bookings/{booking_id}` | Get booking by ID |
| GET | `/api/v1/admin/conversations` | List all call sessions |
| GET | `/api/v1/admin/conversations/{session_id}` | Full history for one session |

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
cp credentials/google-service-account.example.json credentials/google-service-account.json
```

Place your real Google/Firebase service account JSON at `credentials/google-service-account.json` locally. That file is gitignored and must not be committed.

### Environment variables

| Variable | Description |
|----------|-------------|
| `GOOGLE_CALENDAR_ID` | Calendar ID to book into |
| `GOOGLE_SERVICE_ACCOUNT_FILE` | Google service account JSON path |
| `TIMEZONE` | Clinic timezone (default: `Asia/Kolkata`) |
| `TWILIO_ACCOUNT_SID` | Twilio account SID |
| `TWILIO_AUTH_TOKEN` | Twilio auth token |
| `TWILIO_PHONE_NUMBER` | Twilio sender number |
| `FIREBASE_PROJECT_ID` | Firebase project ID |
| `FIREBASE_SERVICE_ACCOUNT_FILE` | Firebase/GCP service account JSON |
| `USE_IN_MEMORY_STORE` | `true` = skip Firestore (local only) |
| `ADMIN_API_KEY` | Admin API authentication key |
| `BASE_URL` | Public API URL (e.g. `http://127.0.0.1:9090` or ngrok URL) |

### Run

```bash
uvicorn src.main:app --reload --host 127.0.0.1 --port 9090
```

- Swagger: `{BASE_URL}/docs`
- VAPI Server URL: `{BASE_URL}/api/v1/vapi/webhook`

## Sample requests

### 1. VAPI webhook — assistant-request

```bash
curl -X POST http://127.0.0.1:9090/api/v1/vapi/webhook \
  -H "Content-Type: application/json" \
  -d "{\"message\":{\"type\":\"assistant-request\",\"call\":{\"id\":\"call-001\",\"customer\":{\"number\":\"+17543342140\"}}}}"
```

### 2. Simulate webhook — tool-calls (name step)

```bash
curl -X POST http://127.0.0.1:9090/api/v1/vapi/simulate/webhook \
  -H "Content-Type: application/json" \
  -d "{\"message\":{\"type\":\"tool-calls\",\"call\":{\"id\":\"call-001\",\"customer\":{\"number\":\"+17543342140\"}},\"toolCallList\":[{\"id\":\"tc-1\",\"name\":\"process_booking_step\",\"parameters\":{\"user_message\":\"My name is Sarah\"}}]}}"
```

Repeat tool-calls with: `"dental cleaning"` → `"next Monday"` → `"2 pm"` → `"yes"`.

### 3. Admin — list conversations

```bash
curl http://127.0.0.1:9090/api/v1/admin/conversations \
  -H "X-Admin-API-Key: your-admin-key"
```

### 4. Admin — get session history

```bash
curl http://127.0.0.1:9090/api/v1/admin/conversations/call-001 \
  -H "X-Admin-API-Key: your-admin-key"
```

## Testing

```bash
python test.py              # Google Calendar
python test_firebase.py     # Firestore
python test_twilio.py       # Twilio: sends test SMS (use --dry-run to skip send)
python test_vapi.py         # VAPI webhook flow (uses BASE_URL from .env)
```

## VAPI integration

1. Expose server: `ngrok http 9090`
2. Set `BASE_URL` in `.env` to your ngrok URL
3. VAPI Dashboard → Phone Number → Server URL: `{BASE_URL}/api/v1/vapi/webhook`
4. Add OpenAI API key in VAPI (assistant uses `gpt-4o`)
5. Call your VAPI number

## Project structure

```
src/
├── main.py
├── core/          settings, prompts, conversation_parser, dependencies
├── routes/        vapi_route.py, admin_route.py
├── services/      webhook, conversation, booking, firestore, calendar, sms
├── integrations/  google_calendar, twilio, firestore
└── schemas/
```

## Author

**Gaurav Singh** — [gaurav26lnct@gmail.com](mailto:gaurav26lnct@gmail.com) · [GitHub](https://github.com/singh-gaurav04)

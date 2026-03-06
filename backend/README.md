## Yousic backend (FastAPI)

### What this is
- **FastAPI** backend with a class-based, LLD-ish structure (domain/entities, ports, repositories, use-cases, transport).
- **Firebase Auth** for identity (client gets ID token; backend verifies via Firebase Admin).
- **Firestore** for rooms + playback state + catalog metadata.
- **WebSockets** for room sync.

### Prerequisites
- Python 3.12+
- A Firebase project (or Emulator Suite)

### Setup

Install deps:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run the API:

```bash
uvicorn app.main:app --reload --port 8000
```

### Firebase credentials

For real Firebase (non-emulator), set:
- `GOOGLE_APPLICATION_CREDENTIALS=/path/to/serviceAccount.json`
- optionally `YOUSIC_FIREBASE_PROJECT_ID=your-project-id`

For emulators, set:
- `YOUSIC_FIREBASE_USE_EMULATORS=true`
- optionally `YOUSIC_FIREBASE_PROJECT_ID=demo-yousic`

### Endpoints
- `GET /health`
- `POST /api/rooms`
- `POST /api/rooms/join`
- `GET /api/tracks`
- `GET /api/rooms/{room_id}/playback`
- `POST /api/rooms/{room_id}/playback/play|pause|seek|track`
- WebSocket: `GET /ws/rooms/{room_id}?token=<FIREBASE_ID_TOKEN>`


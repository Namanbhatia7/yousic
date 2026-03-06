## Yousic

Room-based music sync MVP.

### Structure
- `backend/`: FastAPI + Firebase Admin + WebSockets
- `frontend/`: React Router v7 (Remix-style) + Firebase Auth client + room UI

### Quick start (local)

Start backend:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Start frontend:

```bash
cd frontend
npm install
npm run dev
```

### Firebase
- Create a Firebase project and enable **Email/Password** auth.
- Put Firebase web config into `frontend/.env` (copy from `.env.example`).
- For backend, set `GOOGLE_APPLICATION_CREDENTIALS` to a service account JSON (or use emulators).


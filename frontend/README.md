# Frontend

Static HTML/CSS/JS interface for the medical triage assistant.

Open it through the backend root so the UI can call the API on the same origin:

1. Start the FastAPI backend.
2. Open `http://localhost:8000/`.

The chat UI talks to:

- `POST /api/v1/triage`
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`

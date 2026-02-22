# Chatbot Microservice (Python)

This service hosts the chatbot LLM logic in Python and is called by the Node backend.

## Run

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Set environment variables (copy `.env.example` to `.env`).
4. Start the API:

```bash
uvicorn app:app --host 0.0.0.0 --port 8001 --reload
```

## Endpoints

- `GET /health`
- `POST /chat`
  - Request:
    - `message: string`
    - `history: [{ role: "user" | "assistant" | "system", content: string }]`
  - Response:
    - `reply: string`
    - `model: string`

## Backend Integration

Set this in `server/.env`:

```env
CHATBOT_MICROSERVICE_URL=http://localhost:8001/chat
```

Then client calls Node backend route:

- `POST /api/chatbot/chat`

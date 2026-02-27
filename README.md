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

## Deploy Online

### Option 1: Render

This folder includes `microservice/render.yaml`.

1. Push your repo to GitHub.
2. In Render, create a new Blueprint service from your repo.
3. Render will detect `microservice/render.yaml`.
4. Set env vars in Render:
   - `OPENAI_API_KEY` (required for LLM mode)
   - `OPENAI_MODEL` (default: `gpt-4o-mini`)
   - `SYSTEM_PROMPT` (optional)
5. Deploy and copy your service URL, for example:
   - `https://your-service.onrender.com`

### Option 2: Railway

This folder includes `microservice/railway.json` and `microservice/Procfile`.

1. Create a new Railway project from your GitHub repo.
2. Set the service root to `microservice` (if prompted).
3. Add env vars:
   - `OPENAI_API_KEY`
   - `OPENAI_MODEL=gpt-4o-mini`
   - `SYSTEM_PROMPT` (optional)
4. Deploy and copy your public URL.

## Connect Server to Deployed Microservice

In your `server` deployment env (Vercel), set:

```env
CHATBOT_MICROSERVICE_URL=https://YOUR_MICROSERVICE_DOMAIN/chat
CHATBOT_MICROSERVICE_STREAM_URL=https://YOUR_MICROSERVICE_DOMAIN/chat/stream
```

Then redeploy the server.

## Verify

1. `GET https://YOUR_MICROSERVICE_DOMAIN/health`
2. `POST https://mohfey-server.vercel.app/api/chatbot/chat`
3. `POST https://mohfey-server.vercel.app/api/chatbot/chat/stream`

# Restaurant Recommender

AI-powered restaurant recommendation service inspired by Zomato. Combines structured Zomato dataset filtering with Groq LLM for personalized rankings and explanations.

## Prerequisites

- Python 3.11+
- Node.js 18+
- [Groq API key](https://console.groq.com/)

## Project Structure

```
restaurant-recommender/
├── backend/          # FastAPI application
├── frontend/         # React + TypeScript + Tailwind
├── data/cache/       # Preprocessed dataset cache
└── docs/             # Project documentation
```

## Backend Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # Add your GROQ_API_KEY
uvicorn app.main:app --reload --port 8000
```

Verify the server:

```bash
curl http://localhost:8000/health
# {"status":"ok"}
```

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173).

## Documentation

See project docs on Desktop: `context.md`, `architecture.md`, `implementation-plan.md`, `edge-case.md`.

## Current Phase

**Phase 0 — Project Setup & Foundation** (complete)

- Backend scaffold with `GET /health`
- Frontend React + TypeScript + Tailwind scaffold
- Environment configuration via `.env`

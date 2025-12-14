# Render Backend (Ready)

## Deploy on Render
- Runtime: Python
- Build Command:
  pip install -r requirements.txt
- Start Command:
  uvicorn main:app --host 0.0.0.0 --port $PORT

## Environment Variables
- OPENAI_API_KEY = your OpenAI API key

## Endpoints
- GET /  -> health check
- POST /generate
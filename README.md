# Image Generation App

A full-stack image generation app with a FastAPI backend and Vite React frontend.

## Features

- Generate branded creative images from a prompt.
- Supports Pollinations, Hugging Face, Gemini, and Runway providers.
- Applies a Square Bits watermark to generated images.

## Project Structure

- `backend/` - FastAPI API for prompt enhancement, generation, and watermarking.
- `frontend/` - React/Vite UI for entering prompts and previewing generated images.

## Backend Setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload
```

Add provider keys to `backend/.env` as needed. Pollinations works without an API key.

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```


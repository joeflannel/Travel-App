# LinguaFlash (AI-powered flashcards)

An AI-assisted spaced repetition app for learning languages. Similar to Anki, but with one-click AI-generated, natural example sentences for your new words.

## Features
- Spaced repetition with SM-2 (ease factor, interval, due dates)
- Decks and cards with examples and translations
- AI sentence generation (OpenAI) with graceful local fallback
- Simple HTMX-based UI for rapid card creation and review

## Quickstart

```bash
cd Travel-App
python3 -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Optionally set OPENAI_API_KEY in .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open http://localhost:8000 in your browser.

## Configuration
- `DATABASE_URL`: SQLite file path, default `sqlite:///./data/app.db`
- `OPENAI_API_KEY`: optional. If omitted, a local template-based generator is used

## Tech stack
- FastAPI, SQLModel, SQLite
- Jinja2 templates + HTMX
- OpenAI SDK (optional)

## Dev notes
- On first run, the database and tables are created automatically.
- No authentication yet; single-user local workflow to get started fast.

## Docker

```bash
cd Travel-App
docker build -t linguaflash .
docker run --rm -p 8000:8000 -v %cd%/data:/app/data linguaflash   # Windows CMD
# macOS/Linux: docker run --rm -p 8000:8000 -v "$PWD/data:/app/data" linguaflash
```

Open http://localhost:8000.

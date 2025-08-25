from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv
import os

from .db import init_db
from .routers import decks, cards


def ensure_directories_exist() -> None:
	data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
	if not os.path.exists(data_dir):
		os.makedirs(data_dir, exist_ok=True)


load_dotenv()
ensure_directories_exist()

app = FastAPI(title=os.getenv("APP_NAME", "LinguaFlash"))

templates = Jinja2Templates(directory=os.path.join(os.path.dirname(__file__), "templates"))

static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.on_event("startup")
def on_startup() -> None:
	init_db()


@app.get("/")
def root(_: Request):
	return RedirectResponse(url="/decks", status_code=302)


app.include_router(decks.router)
app.include_router(cards.router)



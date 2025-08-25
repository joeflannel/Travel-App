from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlmodel import select

from ..db import get_session
from ..models import Deck
from fastapi.templating import Jinja2Templates
import os


router = APIRouter(prefix="/decks", tags=["decks"])

templates = Jinja2Templates(directory=os.path.join(os.path.dirname(os.path.dirname(__file__)), "templates"))


@router.get("/", response_class=HTMLResponse)
def list_decks(request: Request):
	with get_session() as session:
		decks = session.exec(select(Deck).order_by(Deck.created_at.desc())).all()
	return templates.TemplateResponse("decks_list.html", {"request": request, "decks": decks})


@router.post("/")
def create_deck(name: str = Form(...), description: str = Form("")):
	deck = Deck(name=name, description=description)
	with get_session() as session:
		session.add(deck)
		session.commit()
		session.refresh(deck)
	return RedirectResponse(url="/decks", status_code=303)



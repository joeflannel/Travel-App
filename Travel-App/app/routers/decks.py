from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlmodel import select

from ..db import get_session
from ..models import Deck, Card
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


@router.get("/{deck_id}", response_class=HTMLResponse)
def deck_detail(request: Request, deck_id: int):
	with get_session() as session:
		deck = session.get(Deck, deck_id)
		if not deck:
			raise HTTPException(status_code=404, detail="Deck not found")
		cards = session.exec(select(Card).where(Card.deck_id == deck_id).order_by(Card.created_at.desc())).all()
	return templates.TemplateResponse("deck_detail.html", {"request": request, "deck": deck, "cards": cards})


@router.post("/{deck_id}/delete")
def delete_deck(deck_id: int):
	with get_session() as session:
		deck = session.get(Deck, deck_id)
		if not deck:
			raise HTTPException(status_code=404, detail="Deck not found")
		# delete cards first (foreign key)
		for c in session.exec(select(Card).where(Card.deck_id == deck_id)).all():
			session.delete(c)
		session.delete(deck)
		session.commit()
	return RedirectResponse(url="/decks", status_code=303)



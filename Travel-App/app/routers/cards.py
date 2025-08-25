from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from sqlmodel import select
from typing import Optional

from ..db import get_session
from ..models import Card, Deck, ReviewLog
from ..scheduler import sm2_schedule
from ..services.ai import generate_example_sentence
from fastapi.templating import Jinja2Templates
import os


router = APIRouter(prefix="/cards", tags=["cards"])

templates = Jinja2Templates(directory=os.path.join(os.path.dirname(os.path.dirname(__file__)), "templates"))


@router.get("/create", response_class=HTMLResponse)
def new_card(request: Request, deck_id: Optional[int] = None):
	with get_session() as session:
		decks = session.exec(select(Deck)).all()
	return templates.TemplateResponse("card_create.html", {"request": request, "decks": decks, "selected_deck_id": deck_id})


@router.post("/create")
def create_card(
	deck_id: int = Form(...),
	front: str = Form(...),
	back: str = Form(...),
	example_sentence: str = Form(""),
	translation: str = Form(""),
):
	card = Card(deck_id=deck_id, front=front.strip(), back=back.strip(), example_sentence=example_sentence.strip() or None, translation=translation.strip() or None)
	with get_session() as session:
		session.add(card)
		session.commit()
	return RedirectResponse(url=f"/decks", status_code=303)


@router.get("/review", response_class=HTMLResponse)
def review_queue(request: Request, deck_id: Optional[int] = None):
	with get_session() as session:
		query = select(Card).where(Card.due_date <= sm2_today())
		if deck_id:
			query = query.where(Card.deck_id == deck_id)
		cards = session.exec(query).all()
		decks = session.exec(select(Deck)).all()
	return templates.TemplateResponse("review_queue.html", {"request": request, "cards": cards, "decks": decks, "selected_deck_id": deck_id})


def sm2_today():
	from datetime import datetime
	return datetime.utcnow().date()


@router.get("/{card_id}", response_class=HTMLResponse)
def view_card(request: Request, card_id: int):
	with get_session() as session:
		card = session.get(Card, card_id)
		if not card:
			raise HTTPException(status_code=404, detail="Card not found")
		deck = session.get(Deck, card.deck_id)
	return templates.TemplateResponse("card_view.html", {"request": request, "card": card, "deck": deck})


@router.post("/{card_id}/review")
def submit_review(card_id: int, quality: int = Form(...)):
	with get_session() as session:
		card = session.get(Card, card_id)
		if not card:
			raise HTTPException(status_code=404, detail="Card not found")
		result = sm2_schedule(card.ease_factor, card.repetitions, card.interval_days, quality)
		log = ReviewLog(
			card_id=card.id,
			quality=quality,
			previous_ease=card.ease_factor,
			new_ease=result.new_ease_factor,
			previous_interval=card.interval_days,
			new_interval=result.new_interval_days,
		)
		card.ease_factor = result.new_ease_factor
		card.repetitions = result.new_repetitions
		card.interval_days = result.new_interval_days
		card.due_date = result.new_due_date
		session.add(log)
		session.add(card)
		session.commit()
	return RedirectResponse(url="/cards/review", status_code=303)


@router.post("/{card_id}/delete")
def delete_card(card_id: int):
	with get_session() as session:
		card = session.get(Card, card_id)
		if not card:
			raise HTTPException(status_code=404, detail="Card not found")
		deck_id = card.deck_id
		session.delete(card)
		session.commit()
	return RedirectResponse(url=f"/decks/{deck_id}", status_code=303)

@router.post("/ai/example")
async def ai_example(word: str = Form(...), language: str = Form("en"), translation_language: str = Form("en")):
	generation = await generate_example_sentence(word=word, language=language, translation_language=translation_language)
	return JSONResponse(generation)



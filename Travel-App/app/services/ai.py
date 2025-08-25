import os
from typing import Dict
import httpx


async def openai_generate(prompt: str) -> str:
	api_key = os.getenv("OPENAI_API_KEY")
	if not api_key:
		raise RuntimeError("OPENAI_API_KEY not set")
	endpoint = "https://api.openai.com/v1/chat/completions"
	model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
	headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
	body = {
		"model": model,
		"messages": [
			{"role": "system", "content": "You are a helpful assistant for generating short natural example sentences for language learners."},
			{"role": "user", "content": prompt},
		],
		"temperature": 0.7,
		"max_tokens": 120,
	}
	async with httpx.AsyncClient(timeout=15) as client:
		resp = await client.post(endpoint, headers=headers, json=body)
		resp.raise_for_status()
		data = resp.json()
		return data["choices"][0]["message"]["content"].strip()


def local_generate(word: str, language: str, translation_language: str) -> Dict[str, str]:
	# Very simple template-based generator as a fallback
	templates = {
		"en": "I try to use '{w}' in a sentence every day.",
		"es": "Intento usar '{w}' en una frase cada día.",
		"fr": "J'essaie d'utiliser '{w}' dans une phrase chaque jour.",
	}
	sentence = templates.get(language, templates["en"]).format(w=word)
	translation = {
		"en": sentence,
		"es": f"(EN) I try to use '{word}' in a sentence every day.",
		"fr": f"(EN) I try to use '{word}' in a sentence every day.",
	}.get(translation_language, sentence)
	return {"sentence": sentence, "translation": translation}


async def generate_example_sentence(word: str, language: str, translation_language: str) -> Dict[str, str]:
	prompt = (
		"Generate one short, natural, everyday sentence in {lang} that uses the word '{w}'. "
		"Also provide a {tl} translation. Output as 'Sentence: ...\nTranslation: ...'"
	).format(lang=language, w=word, tl=translation_language)
	try:
		text = await openai_generate(prompt)
		# Parse simple lines
		lines = [l.strip() for l in text.splitlines() if l.strip()]
		sentence = next((l.split(":", 1)[1].strip() for l in lines if l.lower().startswith("sentence:")), lines[0] if lines else "")
		translation = next((l.split(":", 1)[1].strip() for l in lines if l.lower().startswith("translation:")), "")
		return {"sentence": sentence, "translation": translation}
	except Exception:
		return local_generate(word, language, translation_language)



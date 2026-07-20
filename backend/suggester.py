"""Motore dei suggerimenti: profilo dai repo GitHub + generazione via LLM."""

import json
import os

ALLOWED_DIFFICULTIES = {"facile", "medio", "avanzato"}

SYSTEM_PROMPT = (
    "Sei un consulente tecnico che suggerisce progetti full-stack da fare per hobby. "
    "Analizzi i repository GitHub di una persona e proponi esattamente 6 nuovi progetti "
    "full-stack (frontend + backend) adatti come side project. Ogni progetto deve: "
    "riusare almeno una tecnologia che la persona già conosce, introdurre al massimo "
    "una tecnologia nuova, ed essere completabile in poche settimane di tempo libero. "
    "NON proporre progetti che duplicano o estendono direttamente repository esistenti. "
    'Rispondi SOLO con un oggetto JSON valido con chiave "suggestions": lista di 6 '
    'oggetti con chiavi "title" (stringa), "tagline" (stringa, max 100 caratteri), '
    '"stack" (oggetto con chiavi "frontend", "backend", "database", valori stringa), '
    '"why" (stringa che spiega perché questo progetto è adatto a questa persona '
    'citando i suoi repository o tecnologie), "difficulty" (una tra "facile", "medio", '
    '"avanzato"), "features" (lista di 3 stringhe). Tutti i testi in italiano.'
)


class SuggestionError(Exception):
    """Chiave mancante, errore SDK o risposta LLM non valida."""


def build_profile(username: str, repos: list[dict]) -> dict:
    languages: dict[str, int] = {}
    for repo in repos:
        lang = repo.get("language")
        if lang:
            languages[lang] = languages.get(lang, 0) + 1
    languages = dict(sorted(languages.items(), key=lambda kv: kv[1], reverse=True))
    return {
        "username": username,
        "repo_count": len(repos),
        "languages": languages,
        "repos": repos,
    }


def generate_suggestions(profile: dict) -> list[dict]:
    if not os.environ.get("OPENAI_API_KEY"):
        raise SuggestionError("OPENAI_API_KEY non configurata")

    from openai import OpenAI

    client = OpenAI()
    model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

    recent = sorted(
        profile["repos"], key=lambda r: r["updated_at"], reverse=True
    )[:40]
    compact = {
        "username": profile["username"],
        "languages": profile["languages"],
        "repos": [
            {
                "name": r["name"],
                "language": r["language"],
                "description": (r["description"] or "")[:120],
                "topics": r["topics"],
            }
            for r in recent
        ],
    }

    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": json.dumps(compact, ensure_ascii=False)},
            ],
            response_format={"type": "json_object"},
            timeout=45,
        )
    except Exception as e:
        raise SuggestionError(str(e)) from e

    try:
        suggestions = json.loads(resp.choices[0].message.content)["suggestions"]
    except (json.JSONDecodeError, KeyError, IndexError, TypeError) as e:
        raise SuggestionError("risposta LLM non valida") from e
    if not _is_valid(suggestions):
        raise SuggestionError("risposta LLM non valida")
    return suggestions


def _is_valid(suggestions) -> bool:
    if not isinstance(suggestions, list) or len(suggestions) != 6:
        return False
    for s in suggestions:
        if not isinstance(s, dict):
            return False
        if not all(isinstance(s.get(k), str) for k in ("title", "tagline", "why")):
            return False
        stack = s.get("stack")
        if not isinstance(stack, dict) or not all(
            isinstance(stack.get(k), str) for k in ("frontend", "backend", "database")
        ):
            return False
        if s.get("difficulty") not in ALLOWED_DIFFICULTIES:
            return False
        features = s.get("features")
        if not isinstance(features, list) or not all(
            isinstance(f, str) for f in features
        ):
            return False
    return True

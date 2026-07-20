"""Client minimale per la GitHub REST API: solo listing dei repo pubblici."""

import os

import requests


class GithubUserNotFound(Exception):
    """L'utente richiesto non esiste (GitHub risponde 404)."""


class GithubApiError(Exception):
    """Qualsiasi altra risposta non-200 da GitHub (rate limit, 5xx, ...)."""


def fetch_repos(username: str) -> list[dict]:
    """Ritorna i repo pubblici non-fork di `username`, campi ridotti.

    Solleva GithubUserNotFound (404) o GithubApiError (altri status).
    """
    headers = {"Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    resp = requests.get(
        f"https://api.github.com/users/{username}/repos",
        params={"per_page": 100, "sort": "updated", "type": "owner"},
        headers=headers,
        timeout=10,
    )
    if resp.status_code == 404:
        raise GithubUserNotFound(username)
    if resp.status_code != 200:
        raise GithubApiError(f"errore API GitHub (status {resp.status_code})")
    return [
        {
            "name": r["name"],
            "language": r["language"],
            "description": r["description"],
            "topics": r.get("topics", []),
            "stargazers_count": r["stargazers_count"],
            "updated_at": r["updated_at"],
        }
        for r in resp.json()
        if not r["fork"]
    ]

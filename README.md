# Hobby Project Suggester

A small full-stack app that takes a GitHub username, inspects their public
repositories, and asks an LLM to suggest six full-stack hobby projects tailored
to that person's skills.

- **Backend**: Flask + `openai` SDK, talks to the GitHub REST API and an
  OpenAI-compatible chat completions endpoint.
- **Frontend**: Preact + Vite + TypeScript, single-page UI with profile
  summary and a grid of suggestion cards.

The UI is in Italian; the LLM is prompted to answer in Italian.

## Prerequisites

- Python 3.10+ (the committed venv was created with 3.14)
- Node.js 18+ and npm
- An `OPENAI_API_KEY` (or an OpenAI-compatible endpoint, see below)

## Quick start

```bash
# 1. clone and enter
cd hobby-project-suggester

# 2. create the env file and put your OpenAI key in it
cp backend/.env.example backend/.env
$EDITOR backend/.env   # set OPENAI_API_KEY=sk-...

# 3. install everything and run both dev servers
./run.sh
```

`run.sh` creates `backend/.venv` if needed, installs Python and npm
dependencies, and starts the backend on `http://127.0.0.1:5000` and the Vite
dev server on `http://127.0.0.1:5173`. Press `Ctrl+C` to stop both.

If you prefer to drive things yourself:

```bash
make install         # create venv, install backend + frontend deps
make backend         # terminal 1
make frontend        # terminal 2
```

In development the Vite server proxies `/api/*` to the Flask backend, so
just open `http://127.0.0.1:5173`.

## Production build

```bash
make build           # writes frontend/dist/
make start           # python backend/app.py, serves dist/ at /
```

Then open `http://127.0.0.1:5000`.

## Environment variables

All variables live in `backend/.env` (loaded via `python-dotenv`).

| Variable           | Required | Default                      | Description                                                                 |
| ------------------ | -------- | ---------------------------- | --------------------------------------------------------------------------- |
| `OPENAI_API_KEY`   | yes      | _(none)_                     | API key for the OpenAI-compatible provider.                                 |
| `OPENAI_MODEL`     | no       | `gpt-4o-mini`                | Model name passed to `chat.completions.create`.                             |
| `OPENAI_BASE_URL`  | no       | _(OpenAI default)_           | Override for OpenAI-compatible gateways (e.g. Vercel AI Gateway).           |
| `GITHUB_TOKEN`     | no       | _(none)_                     | Optional PAT. Raises the unauthenticated rate limit from 60 to 5000 req/h. |

The OpenAI SDK is the official `openai` Python client; any provider that
exposes an OpenAI-shaped API works by setting `OPENAI_BASE_URL` (and reusing
`OPENAI_API_KEY` for the gateway token, if applicable).

## Project structure

```
.
├── backend/
│   ├── app.py             # Flask routes + SPA fallback
│   ├── github_client.py   # GitHub REST: list public non-fork repos
│   ├── suggester.py       # Build profile from repos, call LLM, validate output
│   ├── requirements.txt   # Pinned Python dependencies
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── app.tsx        # Top-level component
│   │   ├── api.ts         # Typed fetch wrapper for /api/suggestions
│   │   ├── components/    # ProfileSummary, SuggestionCard
│   │   ├── index.css      # Global styles
│   │   ├── main.tsx       # Preact bootstrap
│   │   └── style.css      # Component styles
│   ├── index.html         # Vite entry
│   └── package.json
├── Makefile               # Convenience targets
├── run.sh                 # One-shot dev launcher
└── README.md
```

## HTTP API

### `GET /api/health`

Liveness probe. Always returns `200 {"status":"ok"}`.

### `POST /api/suggestions`

Request body:

```json
{ "username": "octocat" }
```

Successful response (`200`):

```json
{
  "profile": {
    "username": "octocat",
    "repo_count": 8,
    "languages": { "JavaScript": 4, "Python": 2, "HTML": 1 },
    "repos": [ { "name": "...", "language": "...", ... } ]
  },
  "suggestions": [
    {
      "title": "...",
      "tagline": "...",
      "stack": { "frontend": "...", "backend": "...", "database": "..." },
      "why": "...",
      "difficulty": "facile | medio | avanzato",
      "features": ["...", "...", "..."]
    }
    // ...6 items total
  ]
}
```

Error responses:

| Status | Cause                                                  |
| ------ | ------------------------------------------------------ |
| `400`  | Missing or invalid `username` in the body              |
| `404`  | GitHub user not found                                  |
| `502`  | Upstream GitHub or LLM error                           |
| `503`  | `OPENAI_API_KEY` not configured on the server          |

## Notes and limitations

- Only public, non-fork repositories are considered.
- The LLM is asked to propose projects that reuse at least one known
  technology and introduce at most one new one; suggestions are validated
  against a strict schema in `suggester.py`. Responses that fail validation
  surface as `502 risposta LLM non valida`.
- The frontend `dist/` directory is intentionally not committed (see
  `.gitignore`); build it before running the backend in production.
- There is no caching or persistence: every request hits GitHub and the LLM.
- The app has no authentication, no per-user state, and no rate limiting
  beyond what the upstream providers enforce.

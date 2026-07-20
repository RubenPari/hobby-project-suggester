import os

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory

from github_client import GithubApiError, GithubUserNotFound, fetch_repos
from suggester import SuggestionError, build_profile, generate_suggestions

load_dotenv()

app = Flask(__name__, static_folder="../frontend/dist", static_url_path="/")


@app.get("/api/health")
def health():
    return jsonify({"status": "ok"})


@app.post("/api/suggestions")
def suggestions():
    body = request.get_json(silent=True)
    username = body.get("username") if isinstance(body, dict) else None
    if not isinstance(username, str) or not username.strip():
        return jsonify({"error": "username mancante o non valido"}), 400
    username = username.strip()

    try:
        repos = fetch_repos(username)
    except GithubUserNotFound:
        return jsonify({"error": f"utente GitHub non trovato: {username}"}), 404
    except GithubApiError as e:
        return jsonify({"error": str(e)}), 502

    profile = build_profile(username, repos)
    try:
        result = generate_suggestions(profile)
    except SuggestionError as e:
        status = 503 if "OPENAI_API_KEY" in str(e) else 502
        return jsonify({"error": str(e)}), status
    return jsonify({"profile": profile, "suggestions": result})


@app.get("/", defaults={"path": ""})
@app.get("/<path:path>")
def spa(path):
    if path.startswith("api/"):
        return jsonify({"error": "not found"}), 404
    dist = app.static_folder
    if os.path.exists(os.path.join(dist, "index.html")):
        if path and os.path.exists(os.path.join(dist, path)):
            return send_from_directory(dist, path)
        return send_from_directory(dist, "index.html")
    return jsonify({"error": "frontend non buildato, usa il dev server Vite"}), 404


# La route automatica "static" (registrata per via di static_url_path="/") ombreggerebbe
# il catch-all con un 404 HTML sui path non-file: le faccio delegare tutto alla view SPA.
app.view_functions["static"] = lambda filename: spa(filename)


if __name__ == "__main__":
    app.run(debug=True)

import secrets, sqlite3
from contextlib import closing
from urllib.parse import urlparse
from flask import Flask, request, jsonify, redirect

app = Flask(__name__)


def connect():
    return closing(sqlite3.connect("links.db"))


with connect() as db, db:
    db.execute("""CREATE TABLE IF NOT EXISTS links (
        code TEXT PRIMARY KEY,
        url  TEXT UNIQUE NOT NULL,
        hits INTEGER NOT NULL DEFAULT 0)""")


def valid_url(url):
    if not isinstance(url, str) or len(url) > 2048 or not url.isprintable() or " " in url:
        return False
    try:
        p = urlparse(url)
        p.port  # raises ValueError if the port is invalid
        (p.hostname or "").encode("idna")  # raises ValueError if the host is invalid
        return p.scheme in ("http", "https") and bool(p.hostname)
    except ValueError:
        return False


@app.post("/links")
def create_link():
    try:
        body = request.get_json(silent=True)
    except RecursionError:  # deeply nested JSON
        body = None
    if not isinstance(body, dict):
        return jsonify(error='Field "body" must be a JSON object'), 400

    unknown = sorted(set(body) - {"url"})
    if unknown:
        return jsonify(error=f'Unknown field(s): {", ".join(unknown)}'), 400

    url = body.get("url")
    if not valid_url(url):
        return jsonify(error='Field "url" must be a valid http(s) URL'), 400

    # the same URL returns the same code
    with connect() as db, db:
        db.execute("INSERT INTO links (code, url) VALUES (?, ?) ON CONFLICT(url) DO NOTHING",
                   (secrets.token_urlsafe(4), url))
        code = db.execute("SELECT code FROM links WHERE url = ?", (url,)).fetchone()[0]

    return jsonify(code=code, url=url), 201


@app.get("/<code>")
def follow(code):
    with connect() as db, db:
        row = db.execute("UPDATE links SET hits = hits + 1 WHERE code = ? RETURNING url",
                         (code,)).fetchone()
    if not row:
        return jsonify(error="Unknown code"), 404
    return redirect(row[0], 302)


@app.get("/links/<code>")
def stats(code):
    with connect() as db:
        row = db.execute("SELECT url, hits FROM links WHERE code = ?", (code,)).fetchone()
    if not row:
        return jsonify(error="Unknown code"), 404
    return jsonify(code=code, url=row[0], hits=row[1])


if __name__ == "__main__":
    app.run(port=3000)
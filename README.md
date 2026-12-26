# Short link service

Flask + SQLite.

## Run

    python -m venv .venv
    source .venv/Scripts/activate   # Mac/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    python app.py

## Endpoints

| Method | Path | Result |
|---|---|---|
| POST | `/links` with `{"url": "https://..."}` | 201 `{code, url}`, or 400 naming the field |
| GET | `/<code>` | 302 to the URL, or 404 |
| GET | `/links/<code>` | 200 `{code, url, hits}`, or 404 |

Sending the same URL again returns the same code.

## Why 302 and not 301

Browsers cache a 301, often for a long time. Later visits would skip this server, so hits would not be counted and the target could not be changed or disabled. A 302 is not cached by default, so every visit reaches the server. The cost is one extra request per visit, which is acceptable here.

## Validation

Bad input gets a 400 with a message, before anything is stored:

- the body must be a JSON object
- `url` must be an http(s) URL of at most 2048 characters, without spaces
- unknown fields are rejected

## Tests

    .venv\Scripts\python test_app.py   # Mac/Linux: .venv/bin/python test_app.py

Covers create, repeat create, redirect, hit counting, unknown codes (404) and bad input (400). No running server is needed.
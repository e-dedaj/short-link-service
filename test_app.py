import uuid
from app import app

c = app.test_client()
url = f"https://example.com/?t={uuid.uuid4()}"

# the same create request twice returns the same result
a = c.post("/links", json={"url": url})
b = c.post("/links", json={"url": url})
assert a.status_code == 201 and a.json == b.json
code = a.json["code"]

# follow and count
r = c.get(f"/{code}")
assert r.status_code == 302 and r.location == url
assert c.get(f"/links/{code}").json["hits"] == 1

# unknown code
assert c.get("/does-not-exist").status_code == 404
assert c.get("/links/does-not-exist").status_code == 404

# bad input
for body in ['{bad', '[1]', '{}', '{"url":5}', '{"url":"abc"}', '{"url":"https://a.com","urll":"x"}']:
    r = c.post("/links", data=body, content_type="application/json")
    assert r.status_code == 400, body

print("All tests passed")

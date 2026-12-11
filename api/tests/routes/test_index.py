"""Tests for GET / (`routes/index.py`)."""


def test_index_returns_hello_world_page(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/html")
    assert "Hello, world!" in resp.text

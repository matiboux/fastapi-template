"""Hello world index page."""

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter()

INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>FastAPI Template</title>
</head>
<body>
  <h1>Hello, world!</h1>
  <p>Your FastAPI application is running.</p>
  <ul>
    <li><a href="/docs">Interactive API docs</a></li>
    <li><a href="/health">Health check</a></li>
  </ul>
</body>
</html>
"""


@router.get("/", response_class=HTMLResponse, include_in_schema=False)
async def index():
    """Serve the hello world page."""
    return INDEX_HTML

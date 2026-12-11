"""Pytest fixtures for the test suite."""

import pytest
from fastapi.testclient import TestClient

import app as app_module


@pytest.fixture
def client():
    """TestClient running the application lifespan."""
    with TestClient(app_module.app) as c:
        yield c

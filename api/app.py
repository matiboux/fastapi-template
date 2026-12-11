"""FastAPI application entrypoint."""

import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI

from routes import health, index
from src.config import HOST, LOG_LEVEL, PORT
from src.logging_utils import TraceMiddleware, configure_logging

configure_logging(LOG_LEVEL)
logger = logging.getLogger("app")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run startup and shutdown logic around the application lifetime."""
    start = time.monotonic()
    logger.info("Starting")
    # Initialize shared resources here (e.g. `app.state.client = ...`).
    logger.info("Startup complete in %.1fs, accepting traffic", time.monotonic() - start)
    try:
        yield
    finally:
        logger.info("Shutting down")
        # Release shared resources here.


app = FastAPI(lifespan=lifespan)
app.add_middleware(TraceMiddleware)

app.include_router(index.router)
app.include_router(health.router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=HOST, port=PORT, log_config=None)

#!/usr/bin/env python3
"""
FastAPI server for Home Assistant Add-on
Provides REST API and WebSocket connection to Home Assistant
"""

import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException
from starlette.responses import Response
from starlette.types import Scope

from app.ha_client import HAClient
from app.router import router

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize Home Assistant client
ha_client = HAClient()


# Lifespan events
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting Home Assistant Add-on")
    await ha_client.connect()

    yield

    # Shutdown
    logger.info("Shutting down Home Assistant Add-on")
    await ha_client.disconnect()


# Create FastAPI app
app = FastAPI(
    title="Home Assistant Add-on",
    description="Example add-on with FastAPI backend and React frontend",
    version="1.3.0",
    lifespan=lifespan,
)


class PathNormalizationMiddleware:
    """Collapse double slashes injected by the HA ingress proxy.

    Works for both HTTP and WebSocket scope types.
    """

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] in ("http", "websocket"):
            path = scope["path"]
            while "//" in path:
                path = path.replace("//", "/")
            scope["path"] = path
        await self.app(scope, receive, send)


app.add_middleware(PathNormalizationMiddleware)

# Include routers
app.include_router(router)


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "ha_connected": ha_client.connected}


# WebSocket endpoint for real-time updates
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time Home Assistant updates"""
    await websocket.accept()
    logger.info("WebSocket client connected")

    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            logger.debug(f"Received: {data}")

            # Forward to Home Assistant or process locally
            result = await ha_client.handle_message(data)

            # Send response back
            await websocket.send_json(result)
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        await websocket.close(code=1011, reason=str(e))


# Serve static files (React frontend)
# Must be last - catches all unmatched routes and serves index.html as fallback
frontend_dist = Path(__file__).parent.parent / "frontend" / "dist"


class SPAStaticFiles(StaticFiles):
    """Static files of the single-page application.

    * ``index.html`` is never cached. It references the hashed asset files,
      which change with every release. A cached ``index.html`` makes the
      browser request asset files that no longer exist after an update,
      which breaks the UI with 404 errors.
    * The asset files are cached immutably, their name contains a content hash.
    * Unknown paths without a file extension fall back to ``index.html``,
      so that client-side routes (e.g. ``/scenes``) work on a page reload.
    """

    def file_response(
        self,
        full_path,
        stat_result,
        scope: Scope,
        status_code: int = 200,
    ) -> Response:
        response = super().file_response(full_path, stat_result, scope, status_code)
        if str(full_path).endswith("index.html"):
            response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
            response.headers["Pragma"] = "no-cache"
            response.headers["Expires"] = "0"
        else:
            response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
        return response

    async def get_response(self, path: str, scope: Scope) -> Response:
        try:
            return await super().get_response(path, scope)
        except HTTPException as exc:
            if exc.status_code != 404:
                raise
            filename = path.rsplit("/", 1)[-1]
            if "." in filename or path.startswith(("api/", "ws/")):
                # Missing file (e.g. an outdated asset) or an API route.
                raise
            # Client-side routing: the SPA handles the route.
            return await super().get_response("index.html", scope)


if frontend_dist.exists():
    app.mount("/", SPAStaticFiles(directory=str(frontend_dist), html=True), name="static")

if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", "8000"))
    host = os.getenv("HOST", "0.0.0.0")
    uvicorn.run(app, host=host, port=port, log_level="info")

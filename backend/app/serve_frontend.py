"""Serve the frontend from the backend for simple deployment."""
from fastapi.responses import FileResponse
import os

# Try multiple possible frontend locations
POSSIBLE_DIRS = [
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "frontend"),
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend_files"),
    "/app/frontend_files",
]

FRONTEND_DIR = None
for d in POSSIBLE_DIRS:
    if os.path.isdir(d) and os.path.isfile(os.path.join(d, "index.html")):
        FRONTEND_DIR = d
        break


def setup_frontend(app):
    @app.get("/")
    async def serve_index():
        for d in POSSIBLE_DIRS:
            path = os.path.join(d, "index.html")
            if os.path.isfile(path):
                return FileResponse(path)
        return {"error": "Frontend not found"}

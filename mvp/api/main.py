"""FastAPI app for MVP endpoints.

Loads environment from the repo .env path provided by the user and exposes
selection, event, and learning assignment endpoints. Logic is delegated to
engine modules and LLM-backed agents in mvp/ai.
"""

import os
import logging
from datetime import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

try:
    from dotenv import load_dotenv
except Exception:  # optional dependency
    def load_dotenv(*args, **kwargs):
        return False


def _load_env():
    # Load from absolute path requested by user
    load_dotenv("/Users/vikrambandugula/Desktop/dexter/DrPhishSaaS/.env")
    # Also load default .env if present
    load_dotenv()


_load_env()

logging.basicConfig(
    level=getattr(logging, os.getenv("LOG_LEVEL", "INFO")),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("mvp.api")


app = FastAPI(
    title="PhishGuard MVP API",
    version="0.1.0",
    description="MVP endpoints for phishing training agents",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Mount routes
from .routes import router, tracking_router  # noqa: E402

app.include_router(router, prefix="/api")
app.include_router(tracking_router)  # No prefix for tracking (external URLs)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat(),
        "model": os.getenv("OPENAI_MODEL", "gpt-5-chat"),
    }

# Serve a simple admin dashboard (static HTML)
ADMIN_DIR = os.path.join(os.path.dirname(__file__), "..", "admin")
ADMIN_DIR = os.path.normpath(ADMIN_DIR)
if os.path.isdir(ADMIN_DIR):
    app.mount("/admin", StaticFiles(directory=ADMIN_DIR, html=True), name="admin")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "mvp.api.main:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", 8080)),
        reload=True,
    )

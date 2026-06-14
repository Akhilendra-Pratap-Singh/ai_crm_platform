"""Convenience runner for the Channel Service (TDD §16.3).

Usage (from the `backend/` directory):
    python scripts/run_channel_service.py
"""

import sys
from pathlib import Path

# Allow running as `python scripts/run_channel_service.py` from the backend/
# directory: add the backend root (parent of this script's directory) to
# sys.path so the `channel_service` package can be imported.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import uvicorn

from channel_service.config import settings

if __name__ == "__main__":
    uvicorn.run(
        "channel_service.main:app",
        host="0.0.0.0",
        port=settings.port,
        reload=settings.is_development,
    )

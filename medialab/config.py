import os
from datetime import datetime, timezone

CHECKPOINTS = {"1h": 1, "6h": 6, "24h": 24, "48h": 48, "72h": 72, "7d": 168, "30d": 720}
REVIEW_AT = ("24h", "72h", "7d", "30d")   # checkpoints that trigger a review
MAX_ATTEMPTS = 4                           # retry limit per collection job

IG_API_VERSION = os.environ.get("IG_API_VERSION", "v24.0")
IG_BASE = os.environ.get("IG_BASE", "https://graph.instagram.com")
DAILY_PUBLISH_CAP = int(os.environ.get("DAILY_PUBLISH_CAP", "3"))   # far below Meta's 100/24h


def now() -> datetime:
    """MEDIALAB_NOW lets simulations and backfills run on a virtual clock."""
    v = os.environ.get("MEDIALAB_NOW")
    return datetime.fromisoformat(v) if v else datetime.now(timezone.utc)


def env(name: str, required: bool = True) -> str | None:
    v = os.environ.get(name)
    if required and not v:
        raise SystemExit(f"missing environment variable {name}")
    return v

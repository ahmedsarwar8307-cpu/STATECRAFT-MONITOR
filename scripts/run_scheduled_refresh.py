"""Run the production collector directly from a scheduled runner.

This reuses the authenticated production refresh handler while avoiding the
short-lived Vercel serverless execution window. DATABASE_URL must point to the
production Neon database; CRON_SECRET is used by the same auth check as the API.
"""

import json
import os
import sys
from pathlib import Path


def main() -> int:
    cron_secret = os.getenv("CRON_SECRET", "").strip()
    database_url = os.getenv("DATABASE_URL", "").strip()

    missing = [
        name
        for name, value in (
            ("CRON_SECRET", cron_secret),
            ("DATABASE_URL", database_url),
        )
        if not value
    ]
    if missing:
        print(
            "ERROR: Missing GitHub Actions secret(s): " + ", ".join(missing),
            file=sys.stderr,
        )
        return 1

    # Running a script from scripts/ puts that directory, not the repository
    # root, at sys.path[0]. Add the root so backend.main and src.* imports work.
    repository_root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(repository_root))

    from starlette.requests import Request
    from backend.main import scheduled_news_refresh

    request = Request({
        "type": "http",
        "headers": [
            (b"authorization", f"Bearer {cron_secret}".encode("utf-8")),
        ],
    })

    result = scheduled_news_refresh(request)
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))

    if not result.get("success"):
        print("ERROR: No source returned a successful collection.", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

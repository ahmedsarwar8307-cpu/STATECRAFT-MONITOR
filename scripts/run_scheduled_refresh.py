"""Run the production collector directly from a scheduled runner.

This reuses the authenticated production refresh handler while avoiding the
short-lived Vercel serverless execution window. DATABASE_URL must point to the
production Neon database; CRON_SECRET is used by the same auth check as the API.
"""

import json
import os
import sys

from starlette.requests import Request

from backend.main import scheduled_news_refresh


def main() -> int:
    cron_secret = os.getenv("CRON_SECRET", "").strip()
    database_url = os.getenv("DATABASE_URL", "").strip()

    if not cron_secret:
        print("ERROR: CRON_SECRET is not configured.", file=sys.stderr)
        return 1

    if not database_url:
        print("ERROR: DATABASE_URL is not configured.", file=sys.stderr)
        return 1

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

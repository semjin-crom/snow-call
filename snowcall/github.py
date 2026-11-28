"""Publish to GitHub through the Sprites connector gateway.

The gateway holds the org's GitHub OAuth connection and authenticates on
behalf of this Sprite, so no token ever lives in the Sprite or in this code.
All calls are best-effort: a failure returns False and must never break the
morning brief itself.
"""

import base64
import json
import os
import urllib.request

TIMEOUT = 20

GATEWAY_BASE = os.environ.get(
    "SNOWCALL_GITHUB_GATEWAY",
    "https://api.sprites.dev/v1/gateway/github/09Jk69hFM80umF4ukljyvw",
)
REPO = os.environ.get("SNOWCALL_GITHUB_REPO", "semjin-crom/snow-call")


def _request(method, path, payload=None):
    data = None
    headers = {"Accept": "application/vnd.github+json"}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(
        GATEWAY_BASE.rstrip("/") + path, data=data, headers=headers, method=method
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        body = resp.read().decode("utf-8")
        return json.loads(body) if body else {}


def archive_brief(day, html):
    """Save one day's brief as briefs/brief-<date>.html in the repo.

    Returns True on success. Creates the file, or updates it if the day's
    brief was already archived (e.g. after a forced refresh).
    """
    path = "briefs/brief-%s.html" % day.isoformat()
    api = "/repos/%s/contents/%s" % (REPO, path)
    payload = {
        "message": "Snow Call brief for %s" % day.isoformat(),
        "content": base64.b64encode(html.encode("utf-8")).decode("ascii"),
    }
    try:
        existing = _request("GET", api)
        if isinstance(existing, dict) and existing.get("sha"):
            payload["sha"] = existing["sha"]
    except Exception:
        pass  # most likely a 404: this day has not been archived yet
    try:
        _request("PUT", api, payload)
        return True
    except Exception:
        return False

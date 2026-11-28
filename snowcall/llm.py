# TODO(deploy): The exact endpoint/auth for the Sprites Managed connector
# gateway will be confirmed at deploy time. Env vars are the seam:
# OPENROUTER_API_KEY / OPENROUTER_BASE_URL / OPENROUTER_MODEL. The template
# fallback in render.py must always work with no key set.

import json
import os
import urllib.request

TIMEOUT = 15


def _config():
    return (
        os.environ.get("OPENROUTER_API_KEY"),
        os.environ.get("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
        os.environ.get("OPENROUTER_MODEL", "openai/gpt-4o-mini"),
    )


PROMPT = """You write the morning brief for "Snow Call", a small personal agent
in Sapporo, Japan. Facts: {facts}. Return ONLY a JSON object with keys
"headline" (one short lively sentence about this morning's walk conditions)
and, ONLY if low_snow is true, "haiku" (a 5-7-5 English haiku by a cloud agent
who lives in a datacenter and is homesick for Sapporo's snow). No other keys."""


def generate_texts(brief_facts):
    """Polish the brief via OpenRouter. Returns dict or None on any failure.

    On success: {"headline": str, "haiku": str (only on low-snow days)}.
    """
    api_key, base_url, model = _config()
    if not api_key:
        return None

    body = json.dumps({
        "model": model,
        "max_tokens": 300,
        "messages": [{
            "role": "user",
            "content": PROMPT.format(
                facts=json.dumps(brief_facts, ensure_ascii=True)
            ),
        }],
    }).encode("utf-8")

    req = urllib.request.Request(
        "%s/chat/completions" % base_url.rstrip("/"),
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer %s" % api_key,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        content = payload["choices"][0]["message"]["content"]
        text = content.strip()
        if text.startswith("```"):  # strip markdown fences if the model adds them
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
            text = text.strip()
        data = json.loads(text)
        out = {}
        if isinstance(data.get("headline"), str) and data["headline"].strip():
            out["headline"] = data["headline"].strip()
        if isinstance(data.get("haiku"), str) and data["haiku"].strip():
            # Accept only a clean 3-line haiku; anything else falls back to
            # the built-in templates (whose 5-7-5 is verified).
            lines = [l.strip() for l in data["haiku"].splitlines() if l.strip()]
            if len(lines) == 3:
                out["haiku"] = "\n".join(lines)
        return out or None
    except Exception:
        return None

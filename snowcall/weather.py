"""Fetch yesterday's and today's Sapporo weather from Open-Meteo (no API key)."""

import datetime
import json
import urllib.request

try:
    from zoneinfo import ZoneInfo
    TOKYO = ZoneInfo("Asia/Tokyo")
except Exception:  # minimal images without tzdata
    TOKYO = datetime.timezone(datetime.timedelta(hours=9))

URL = (
    "https://api.open-meteo.com/v1/forecast"
    "?latitude=43.06&longitude=141.35"
    "&daily=weather_code,snowfall_sum,temperature_2m_max,temperature_2m_min"
    "&timezone=Asia%2FTokyo&past_days=1&forecast_days=1"
)
TIMEOUT = 8


class WeatherError(RuntimeError):
    pass


def now_tokyo_date():
    """Today's date in Sapporo (Asia/Tokyo)."""
    return datetime.datetime.now(TOKYO).date()


def fetch_weather():
    """Return a dict with yesterday's and today's daily weather for Sapporo.

    Keys: snowfall_today, temp_max_today, temp_min_today, weather_code_today,
    snowfall_yesterday, temp_max_yesterday.
    """
    try:
        with urllib.request.urlopen(URL, timeout=TIMEOUT) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        raise WeatherError("Could not fetch weather from Open-Meteo: %s" % exc)

    daily = payload.get("daily") or {}
    times = daily.get("time") or []
    if len(times) < 2:
        raise WeatherError("Open-Meteo response has fewer than 2 daily entries")

    # With past_days=1&forecast_days=1 the array is [yesterday, today].
    # Confirm against the 'time' array instead of assuming.
    today_iso = now_tokyo_date().isoformat()
    if times[-1] == today_iso:
        idx, y_idx = len(times) - 1, len(times) - 2
    elif times[0] == today_iso:
        idx, y_idx = 0, None
    else:  # clock skew or stale cache: fall back to the last two entries
        idx, y_idx = len(times) - 1, len(times) - 2

    def _num(key, i):
        if i is None:
            return 0.0
        vals = daily.get(key) or []
        v = vals[i] if i < len(vals) else None
        if v is None:
            # Missing data must fail loudly: silently treating it as 0.0
            # would produce a confident, wrong brief.
            raise WeatherError("Open-Meteo returned no value for %r" % key)
        return float(v)

    def _code(i):
        vals = daily.get("weather_code") or []
        v = vals[i] if i < len(vals) else None
        return int(v) if v is not None else -1

    return {
        "snowfall_today": _num("snowfall_sum", idx),
        "temp_max_today": _num("temperature_2m_max", idx),
        "temp_min_today": _num("temperature_2m_min", idx),
        "weather_code_today": _code(idx),
        "snowfall_yesterday": _num("snowfall_sum", y_idx),
        "temp_max_yesterday": _num("temperature_2m_max", y_idx),
    }

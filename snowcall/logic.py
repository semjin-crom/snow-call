"""Pure judgment logic for Snow Call — no I/O, easy to unit-test."""

import math
import os
from datetime import datetime, timedelta


def _walk_minutes():
    try:
        return max(0, int(os.environ.get("SNOWCALL_WALK_MINUTES", "8")))
    except ValueError:
        return 8


def _departure():
    """Usual departure 'HH:MM'; any malformed env value falls back to 08:00."""
    raw = os.environ.get("SNOWCALL_DEPARTURE", "08:00").strip()
    try:
        h, m = (int(x) for x in raw.split(":"))
        datetime(2000, 1, 1, h, m)  # range check
        return "%02d:%02d" % (h, m)
    except (ValueError, TypeError):
        return "08:00"


def road_state(w):
    """Classify the road: 'fresh snow', 'packed snow', 'ice', or 'dry'."""
    if w["snowfall_today"] >= 1.0:
        return "fresh snow"
    if w["snowfall_yesterday"] >= 2.0 and w["temp_max_today"] <= 1:
        return "packed snow"
    if w["temp_min_today"] <= -1 and w["temp_max_yesterday"] >= 2:
        return "ice"  # melted yesterday, refrozen overnight
    if w["snowfall_yesterday"] >= 0.3 and w["temp_min_today"] <= -1:
        return "ice"
    return "dry"


ROAD_MULTIPLIER = {"fresh snow": 1.5, "packed snow": 1.8, "ice": 2.0, "dry": 1.0}


def shoveling_minutes(w):
    """Minutes of shoveling: 0 (none), or 3 / 10 / 20 by snow depth."""
    s = w["snowfall_today"]
    if s < 1.0:
        return 0
    if s <= 3.0:
        return 3
    if s <= 10.0:
        return 10
    return 20


def shoes(w, road):
    if road == "ice":
        return "Winter boots with ice grips"
    if w["snowfall_today"] >= 5.0:
        return "Snow boots"
    if road in ("fresh snow", "packed snow"):
        return "Winter boots with ice grips"
    return "Everyday shoes"


def compute(w):
    """Turn a weather dict into everything the brief needs."""
    road = road_state(w)
    multiplier = ROAD_MULTIPLIER[road]
    walk = _walk_minutes()
    extra_walk = math.ceil(walk * (multiplier - 1))
    shovel = shoveling_minutes(w)
    leave_early = extra_walk + shovel

    dep = _departure()
    h, m = (int(x) for x in dep.split(":"))
    base = datetime(2000, 1, 1, h, m) - timedelta(minutes=leave_early)
    new_dep = base.strftime("%H:%M")

    if leave_early == 0:
        early_text = "no need to leave early"
    else:
        early_text = "leave %d minutes earlier than usual" % leave_early

    low_snow = w["snowfall_today"] < 1.0

    # Short, plain-English reasons for the cards. Note: snowfall figures are
    # the day's forecast totals, so the wording says "forecast", not "fell".
    if road == "fresh snow":
        road_reason = "%.1f cm of snow is forecast for today." % w["snowfall_today"]
    elif road == "packed snow":
        road_reason = (
            "%.1f cm fell yesterday and it stays below freezing today, "
            "so the snow is packed down." % w["snowfall_yesterday"]
        )
    elif road == "ice":
        road_reason = "Below freezing this morning — the road has icy patches."
    else:
        road_reason = "Little to no snow, and it's mild out."

    if road == "dry":
        shoe_reason = "The road is dry, so your everyday shoes are fine."
    elif road == "ice":
        shoe_reason = "Icy patches call for boots with ice grips."
    elif w["snowfall_today"] >= 5.0:
        shoe_reason = "Deep snow today — tall snow boots keep your feet dry."
    else:
        shoe_reason = "Snow on the ground — grippy boots are the safer choice."

    if shovel == 0:
        if w["snowfall_today"] == 0:
            shovel_reason = "No new snow — nothing to clear."
        else:
            shovel_reason = "Only %.1f cm of new snow — nothing to clear." % w["snowfall_today"]
    else:
        shovel_reason = "%.1f cm of new snow is forecast — it needs clearing before you go." % w["snowfall_today"]

    if leave_early == 0:
        dep_reason = "Roads are normal — your usual departure works."
    else:
        dep_reason = (
            "Leave %d minutes earlier than usual: walking takes %d minutes longer%s."
            % (leave_early, extra_walk, ", plus %d minutes of shoveling" % shovel if shovel else "")
        )

    return {
        "road": road,
        "extra_walk_minutes": extra_walk,
        "shoveling_minutes": shovel,
        "leave_early_minutes": leave_early,
        "early_text": early_text,
        "usual_departure": dep,
        "departure": new_dep,
        "shoes": shoes(w, road),
        "low_snow": low_snow,
        "reasons": {
            "road": road_reason,
            "departure": dep_reason,
            "shoes": shoe_reason,
            "shoveling": shovel_reason,
        },
    }

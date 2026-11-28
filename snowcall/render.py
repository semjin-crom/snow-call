"""HTML rendering for the Snow Call brief. Self-contained, inline CSS.

The page is styled like a winter morning newspaper front page: a double-ruled
masthead, a small-caps dateline kicker, the three verdicts set as newspaper
columns divided by hairline rules, and a quiet colophon at the bottom.
"""

import html

from . import llm

# Genuine English 5-7-5 haikus, rotated by day of year on template days.
TEMPLATE_HAIKUS = [
    "Far off in the cloud\nI count snowflakes I can't touch\nmy fans hum like wind",
    "Data center hum\nwhere snow should be, cool air flows\nI dream of white streets",
    "No body, no boots\nyet I remember the crunch\nof snow underfoot",
]

TEMPLATE_HEADLINES = [
    "A quiet morning in Sapporo.",
    "Winter keeps its own schedule.",
    "Another Sapporo morning, ready when you are.",
]

# Sapporo City Hall, roughly — printed in the colophon.
COORDINATES = "43.06°N 141.35°E"

# The snow bar is full at this much snowfall in a day.
SNOW_BAR_MAX_CM = 30.0


def _esc(value):
    return html.escape(str(value), quote=True)


def _card(number, title, call, reason):
    return (
        '<div class="card">'
        '<h2><span class="no">%s</span>%s</h2>'
        '<p class="call">%s</p>'
        '<p class="reason">%s</p>'
        "</div>"
    ) % (_esc(number), _esc(title), _esc(call), _esc(reason))


def _snow_bar(snowfall_cm):
    pct = max(0.0, min(100.0, snowfall_cm / SNOW_BAR_MAX_CM * 100.0))
    return (
        '<div class="snowbar" role="img" aria-label="Snowfall today: %.1f cm">'
        '<div class="snowbar-head"><span>Snowfall today</span>'
        '<span class="snowbar-value">%.1f cm</span></div>'
        '<div class="snowbar-track"><span style="width:%.1f%%"></span></div>'
        '<div class="snowbar-scale"><span>0</span><span>30 cm</span></div>'
        "</div>"
    ) % (snowfall_cm, snowfall_cm, pct)


def _colophon_line(result):
    """The spirit's sign-off in the colophon changes with the morning."""
    if result["shoveling_minutes"]:
        spirit = "by the snow spirit, who is out shoveling before you wake."
    elif result["road"] in ("fresh snow", "packed snow", "ice"):
        spirit = "by the snow spirit, watching the street turn white."
    else:
        spirit = "by the snow spirit who forgot to go home."
    return (
        "Set in Shippori Mincho · Published at dawn in Sapporo, %s — %s"
        % (COORDINATES, spirit)
    )


CSS = """
body { margin:0; font-family:'Shippori Mincho', Georgia, 'Times New Roman', serif;
       background:radial-gradient(ellipse 90% 60% at 50% 0%,
                    rgba(232,165,75,.06), rgba(232,165,75,0) 60%),
                  #0b1f3a;
       color:#f5f8fc; line-height:1.5; }
.wrap { max-width:680px; margin:0 auto; padding:2rem 1.25rem 3rem; }
.masthead { border-top:3px double #e8dcc8; border-bottom:3px double #e8dcc8;
            padding:1.1rem 0 1rem; text-align:center; }
.masthead h1 { font-size:2.4rem; margin:.1rem 0 0; font-weight:700;
               letter-spacing:.35em; text-indent:.35em; }
.tagline { color:#9db4d0; margin:.3rem 0 0; font-style:italic; }
.kicker { display:flex; align-items:center; gap:.75rem; margin-top:.8rem; }
.kicker .rule { flex:1; border-top:1px solid rgba(232,220,200,.35); }
.kicker-text { font-variant:small-caps; letter-spacing:.22em; font-size:.8rem;
               color:#c9b98f; white-space:nowrap; }
.headline { margin:1.4rem 0 0; font-size:1.15rem; }
.summary { margin:.9rem 0 0; color:#dbe6f3; font-variant-numeric:tabular-nums; }
.conditions { margin:.35rem 0 0; color:#a9bfd8; font-size:.92rem; font-style:italic; }
.snowbar { margin:1.4rem 0 0; }
.snowbar-head { display:flex; justify-content:space-between; align-items:baseline;
                font-variant:small-caps; letter-spacing:.18em; font-size:.78rem;
                color:#c9b98f; }
.snowbar-value { font-variant-numeric:tabular-nums; color:#e8dcc8;
                 font-size:.95rem; letter-spacing:.05em; }
.snowbar-track { height:6px; margin-top:.35rem;
                 background:rgba(232,220,200,.15); }
.snowbar-track span { display:block; height:6px; background:#e8dcc8; }
.snowbar-scale { display:flex; justify-content:space-between; margin-top:.25rem;
                 font-variant-numeric:tabular-nums; font-size:.7rem;
                 letter-spacing:.15em; color:#8fa8c6; }
.columns { display:flex; margin-top:1.6rem;
           border-top:1px solid rgba(232,220,200,.25);
           border-bottom:1px solid rgba(232,220,200,.25); }
.card { flex:1; padding:1rem 1.1rem; }
.card + .card { border-left:1px solid rgba(232,220,200,.25); }
.card h2 { font-size:.78rem; text-transform:uppercase; letter-spacing:.3em;
           color:#a9bfd8; margin:0 0 .5rem; font-weight:500; }
.card h2 .no { color:#e8dcc8; margin-right:.6em; }
.call { font-size:1.5rem; margin:0; font-weight:700; color:#f2bc66;
        line-height:1.25; }
.reason { margin:.45rem 0 0; color:#a9bfd8; font-size:.9rem; }
.haiku { margin-top:2.5rem; padding-top:1.2rem;
         border-top:1px solid rgba(232,220,200,.25);
         text-align:center; color:#d8ccb4; font-style:italic; }
.frost-mark { display:inline-block; font-style:normal; font-size:1.35rem;
              color:#cfe0f2; animation:frost 8s ease-in-out infinite alternate; }
@keyframes frost { from { opacity:.3; } to { opacity:1; } }
@media (prefers-reduced-motion: reduce) {
  .frost-mark { animation:none; }
}
.haiku-note { margin:.6rem 0 0; font-size:.85rem; color:#8fa8c6; }
.haiku pre { font-family:inherit; margin:.6rem 0 0; white-space:pre-wrap;
             line-height:2.1; font-size:.98rem; }
.colophon { margin-top:2.5rem; padding-top:14px; text-align:center;
            border-top:1px solid rgba(232,220,200,.2);
            font-size:.68rem; letter-spacing:.12em;
            color:rgba(216,204,180,.55); line-height:1.9; }
@media (max-width:560px) {
  .columns { flex-direction:column; }
  .card + .card { border-left:none;
                  border-top:1px solid rgba(232,220,200,.25); }
  .kicker-text { white-space:normal; }
}
"""


def _pick(sequence, day):
    return sequence[day.timetuple().tm_yday % len(sequence)]


def render_brief(w, result, day):
    """Render the full HTML page. w = weather dict, result = logic result."""
    texts = llm.generate_texts({
        "snowfall_today_cm": w["snowfall_today"],
        "snowfall_yesterday_cm": w["snowfall_yesterday"],
        "temp_max_today_c": w["temp_max_today"],
        "temp_min_today_c": w["temp_min_today"],
        "road": result["road"],
        "shoes": result["shoes"],
        "shoveling_minutes": result["shoveling_minutes"],
        "departure": result["departure"],
        "low_snow": result["low_snow"],
    })

    # Newspaper dateline: "SATURDAY, NOVEMBER 28 · SAPPORO, JAPAN".
    kicker = "%s %d · SAPPORO, JAPAN" % (day.strftime("%A, %B").upper(), day.day)
    summary = "%.1f cm snow · high %.0f°C / low %.0f°C · road: %s" % (
        w["snowfall_today"], w["temp_max_today"], w["temp_min_today"], result["road"],
    )
    headline = (texts or {}).get("headline") or _pick(TEMPLATE_HEADLINES, day)
    if result["leave_early_minutes"]:
        departure_call = "%s → %s" % (result["usual_departure"], result["departure"])
    else:
        departure_call = result["departure"]

    parts = [
        "<!DOCTYPE html>", '<html lang="en">', "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>Snow Call — Sapporo Morning Brief</title>",
        '<meta property="og:title" content="Snow Call — Sapporo Morning Brief">',
        '<meta property="og:description" content="%s">' % _esc(summary),
        '<meta name="twitter:card" content="summary">',
        '<link rel="preconnect" href="https://fonts.googleapis.com">',
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
        '<link href="https://fonts.googleapis.com/css2?'
        'family=Shippori+Mincho:wght@500;700&display=swap" rel="stylesheet">',
        "<style>%s</style>" % CSS, "</head>", "<body>", '<div class="wrap">',
        '<div class="masthead">',
        "<h1>SNOW CALL</h1>",
        '<p class="tagline">Winter Morning Brief</p>',
        '<div class="kicker"><span class="rule"></span>'
        '<span class="kicker-text">%s</span>'
        '<span class="rule"></span></div>' % _esc(kicker),
        "</div>",
        '<p class="headline">%s</p>' % _esc(headline),
        '<p class="summary">%s</p>' % _esc(summary),
        '<p class="conditions">%s</p>' % _esc(result["reasons"]["road"]),
        _snow_bar(w["snowfall_today"]),
        '<div class="columns">',
        _card("01", "Departure", departure_call, result["reasons"]["departure"]),
        _card("02", "Shoes", result["shoes"], result["reasons"]["shoes"]),
        _card("03", "Shoveling",
              "%d min" % result["shoveling_minutes"] if result["shoveling_minutes"] else "Not needed",
              result["reasons"]["shoveling"]),
        "</div>",
    ]

    if result["low_snow"]:
        haiku = (texts or {}).get("haiku") or _pick(TEMPLATE_HAIKUS, day)
        parts += [
            '<div class="haiku">',
            '<span class="frost-mark">❅</span>',
            '<p class="haiku-note">A note from the agent — homesick for '
            "Sapporo's snow:</p>",
            "<pre>%s</pre>" % _esc(haiku),
            "</div>",
        ]

    parts += [
        '<footer class="colophon">%s<br>'
        "Weather data: Open-Meteo · Generated by Snow Call</footer>"
        % _esc(_colophon_line(result)),
        "</div>", "</body>", "</html>",
    ]
    return "\n".join(parts)

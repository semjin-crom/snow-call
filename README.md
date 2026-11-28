# Snow Call

A tiny personal agent that makes the call on snowy mornings in Sapporo, Japan.

Forecasts give you data. Snow Call gives you decisions. When it wakes up, it checks today's weather and snowfall, then answers the three questions that actually matter before you leave home:

- **Departure** — what time to leave (earlier than usual, if the roads demand it)
- **Shoes** — winter boots with ice grips, snow boots, or everyday shoes
- **Shoveling** — whether the snow needs clearing, and roughly how long it takes

The result is served as a one-page morning brief at the agent's URL.

## How it works

Snow Call runs on a [Fly.io Sprite](https://fly.io) — a small Linux machine that sleeps when idle and wakes on HTTP requests. It is designed around that lifecycle:

1. A request comes in. The agent first looks on its persistent disk for today's brief (`data/brief-YYYY-MM-DD.html`, dated in Asia/Tokyo).
2. If today's brief already exists, it is served as-is — no weather call, no waiting.
3. If not, the agent fetches live data from [Open-Meteo](https://open-meteo.com) (free, no API key), runs the judgment logic, renders the brief as a self-contained HTML page, saves it to disk, and serves it.

Because the disk persists while the process does not, the brief is generated at most once per day no matter how often the Sprite sleeps and wakes.

## The judgment logic

The rules are deliberately simple and explainable — each card shows its reason:

- **Road state** is estimated from today's and yesterday's snowfall and temperatures: *fresh snow* (≥ 1 cm today), *packed snow* (heavy snow yesterday, still cold today), *ice* (yesterday's melt refrozen overnight, or a dusting frozen hard), or *dry*.
- **Departure**: slippery roads slow the walk to the station. Walking time (8 minutes by default) is multiplied by a road factor — packed snow ×1.8, ice ×2.0, fresh snow ×1.5, dry ×1.0 — and any shoveling time is added on top. Departure moves earlier by that total.
- **Shoes**: ice means boots with ice grips; deep fresh snow (≥ 5 cm) means snow boots; other snow means grippy boots; dry roads mean everyday shoes.
- **Shoveling**: needed from 1 cm of new snow — about 3 minutes up to 3 cm, 10 minutes up to 10 cm, 20 minutes beyond that.

These constants come from real winter mornings in Sapporo, tuned over several winters of walking to the station.

## Connectors

- **GitHub (Sprites connector, OAuth)** — the one connector Snow Call actually uses. Through the Sprites gateway (`api.sprites.dev/v1/gateway/github/<connection-id>`), the agent publishes its own source code to this repository and archives every day's brief under `briefs/`. The gateway authenticates on the Sprite's behalf, so no GitHub token ever enters the Sprite. If the gateway is unreachable, archiving is skipped silently — the brief itself always works.
- **OpenRouter** — not connected. `llm.py` is an optional seam that would polish the brief's headline and haiku via an OpenAI-compatible endpoint (`OPENROUTER_API_KEY`, `OPENROUTER_BASE_URL`, `OPENROUTER_MODEL`). As deployed, no key is configured, so the brief uses its built-in template text, including the haiku.

Weather data comes from the Open-Meteo public API, fetched directly by the agent; it needs no key and no connector.

## The haiku

One quirk: the agent lives in the cloud but is homesick for Sapporo's snow. On days with barely any snowfall (under 1 cm), there is little advice to give — so instead of a lecture, the brief signs off with a short English haiku (5-7-5), written by the model when available or picked from built-in templates.

## The design

The brief is styled as a winter morning newspaper front page, set in Shippori Mincho on deep navy: a double-ruled masthead, a small-caps dateline ("SATURDAY, NOVEMBER 28 · SAPPORO, JAPAN"), a thin bar chart of the day's snowfall, and the three verdicts set as newspaper columns divided by hairline rules — amber is reserved for the verdicts themselves. On low-snow days the haiku gets its own poetry column under a slowly pulsing ❅ (disabled for reduced-motion readers), and the colophon at the bottom signs off in the snow spirit's voice, which changes with the weather.

## Running it

Requires Python 3.10+ — standard library only, nothing to install.

```sh
# One-shot: generate today's brief into data/ and print its path
python3 app.py --generate

# Server mode (what runs on the Sprite)
python3 app.py            # listens on 0.0.0.0:$PORT (default 8080)
curl localhost:8080/        # today's brief
curl localhost:8080/health  # -> ok
```

### Configuration (environment variables)

| Variable | Default | Meaning |
|---|---|---|
| `PORT` | `8080` | HTTP listen port |
| `SNOWCALL_DEPARTURE` | `08:00` | Usual departure time (HH:MM) |
| `SNOWCALL_WALK_MINUTES` | `8` | One-way walking time the road factor applies to |
| `OPENROUTER_API_KEY` | — | Enables LLM-polished text; unset = templates |
| `OPENROUTER_BASE_URL` | `https://openrouter.ai/api/v1` | OpenAI-compatible endpoint |
| `OPENROUTER_MODEL` | `openai/gpt-4o-mini` | Model for headline / haiku |

## Layout

```
app.py               entry point: HTTP server + --generate CLI
publish_code.py      one-shot: publish this source to GitHub via the connector
snowcall/
  weather.py         Open-Meteo fetch (yesterday + today, Asia/Tokyo)
  logic.py           pure judgment logic (no I/O, unit-testable)
  llm.py             optional OpenRouter text generation, graceful fallback
  github.py          GitHub publishing through the Sprites connector gateway
  render.py          self-contained HTML rendering (inline CSS)
briefs/              the agent's own archive of its daily briefs (in the repo)
sample/              a real generated brief (Sapporo, 2026-11-28)
```

## Deploying to a Sprite (outline)

1. Create a Sprite and copy this repository onto its persistent disk.
2. Run the server as the Sprite's service/command: `python3 app.py` (it binds `0.0.0.0:$PORT`).
3. Connect GitHub in the Sprites dashboard (OAuth) and allow this Sprite to use the connection. The agent finds the gateway via `SNOWCALL_GITHUB_GATEWAY` / `SNOWCALL_GITHUB_REPO` if set, and otherwise uses the connection created for this project. Run `python3 publish_code.py` once inside the Sprite to publish the source.
4. Open the Sprite's URL — the first request of the day generates the brief; later requests serve the cached page from `data/`. Each generated brief is also archived to `briefs/` in this repository through the connector.

Operational notes:

- The brief is cached per day on purpose. To force a fresh one (for example after setting the OpenRouter key), open `/?refresh=1` once, or delete the `data/` directory.
- If weather data cannot be fetched, the agent answers with a short "please retry" page rather than a made-up brief.

## Origin

Snow Call is the agent version of "Fuyu no Asa Judge" (Winter Morning Judge), an app the author built for Google's AI Challenge in Japan. Same idea, new home: instead of an app you open, it is an agent that wakes up on its own small server and has the answer ready.

Weather data: [Open-Meteo](https://open-meteo.com). Built for Fly.io Hacksgiving 2026.

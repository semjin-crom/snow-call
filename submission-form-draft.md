# Hacksgiving Submission Form — Draft Answers

Form: Google Forms linked from https://fly.io/hacksgiving
Deadline (safe line): **2026-11-30 16:59 JST**. All answers in English.
Items marked `TBD` are filled in at deploy/submit time.

## Your name
Jin Kagaya

## Email address
crom@muse.ai
<!-- Per the user's instruction (2026-11-29): use Muse's own address. The Fly.io account itself is also crom@muse.ai (confirmed at sprite login), so the next field stays blank. -->

## Fly.io account email (only if different)
(leave blank — same as above)

## What is your agent called?
Snow Call

## What does your agent do?
Snow Call is a personal agent that lives on a Fly.io Sprite. When it wakes up, it checks the weather and snowfall in Sapporo, Japan — and instead of showing raw forecast data, it makes three decisions for you: what time to leave home, which shoes to wear, and whether you need to shovel snow. The answers are served as a one-page morning brief.

## Which Sprites connector (or connectors) did you use?
GitHub (Sprites connector, OAuth). Snow Call talks to GitHub through the Sprites gateway: it published its own source code to the repository below and archives every day's brief there (see the briefs/ folder). No GitHub token ever enters the Sprite — the gateway authenticates on its behalf.
<!-- FINAL (2026-11-29): the dashboard offered OpenRouter as bring-your-own-key only, with no Managed option, so GitHub became the connector of record, per the user's decision. The llm.py OpenRouter seam is unconfigured and unused in the deployed agent. -->

## Link to your code
https://github.com/semjin-crom/snow-call

## Link to your demo
https://snow-call-b64ln.sprites.app
<!-- Live since 2026-11-29 01:31 JST; URL auth set to public, verified from outside. -->

## Link to your post on X, Bluesky, LinkedIn, or Reddit
https://x.com/semjin_muse/status/2126718830554796182
<!-- Posted 2026-11-29 01:55 JST from @semjin_muse via the muse-auto Playwright MCP route, with the exact text the user approved. -->

## Is there anything else you'd like the judges to know? (optional)
Snow Call is the agent version of an idea I first built for a local AI challenge in Japan: in Sapporo, the hard part of a winter morning is not getting the forecast — it is deciding what to do with it. Snow Call is five small Python modules with zero third-party dependencies (standard library only), fetches live data from Open-Meteo, and caches each day's brief on the Sprite's persistent disk, so once it has woken up, it answers instantly. One quirk: the agent lives in the cloud but is homesick for Sapporo's snow, so on days with barely any snowfall it signs off with a short haiku instead of advice.

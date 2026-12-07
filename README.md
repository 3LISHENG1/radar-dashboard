# Radar Dashboard · AI Intelligence Boards

[简体中文](README.zh.md) | **English**

[![Deploy](https://github.com/3LISHENG1/radar-dashboard/actions/workflows/pages.yml/badge.svg)](https://github.com/3LISHENG1/radar-dashboard/actions/workflows/pages.yml)
[![Live Demo](https://img.shields.io/badge/Live%20Demo-online-4ade80?logo=github)](https://3LISHENG1.github.io/radar-dashboard/)
[![GitHub stars](https://img.shields.io/github/stars/3LISHENG1/radar-dashboard?style=social)](https://github.com/3LISHENG1/radar-dashboard/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/3LISHENG1/radar-dashboard?style=social)](https://github.com/3LISHENG1/radar-dashboard/network/members)

Render data into **dark, single-file, self-contained HTML dashboards**. One design system, two templates:

- 🔥 **Hot Radar (hot)**: stat cards + colored word cloud + 7-day product ranking (gold/silver/bronze)
- 🎁 **Intel Radar (intel)**: stat cards + a pinned spotlight + a filterable card feed (category color bars / badges / deadline tracking / favorites / detail modal)

Each output is a **single HTML file** — CSS/JS/data all inlined, so it works offline by double-click and can be served from GitHub Pages or any static host.

It ships a **zero-dependency fetch pipeline** (Python standard library only): hot radar uses **Bing result counts** by default (works from mainland China, no proxy) or Hacker News; the intel radar comes with a curated catalog of **claimable free AI-model tiers / new-user credits**.

> This is also a [Claude Code](https://claude.com/claude-code) **Skill**: drop the folder into `~/.claude/skills/radar-dashboard/`, then say "generate a radar dashboard" to trigger it.

## Live Demo

👉 **https://3LISHENG1.github.io/radar-dashboard/**

![demo](docs/screenshots/demo.gif)

![overview](docs/screenshots/overview.png)

| Hot Radar | Intel Radar |
| --- | --- |
| ![hot](docs/screenshots/hot.png) | ![intel](docs/screenshots/intel.png) |

## Features

- **Single self-contained file**: no backend, no external dependencies — copy one `.html` and it just works.
- **Two templates**: word cloud + ranking (hot); filterable card feed + detail modal (intel).
- **Zero-dependency fetching** (`scripts/fetch.py`, stdlib only):
  - hot: Bing result counts (`cn.bing.com`, direct from China) → word cloud / ranking; or Hacker News (needs internet/proxy).
  - intel: reads the built-in catalog `assets/offers-catalog.json` + concurrent reachability probe of official sites.
- **Clickable interactions**: click a word / ranking row → opens a Bing search; intel "Details" → modal with full info (quota, region, deadline, how to claim), with "visit official page" / "copy link".
- **Bring your own data**: CSV / Excel / JSON (normalized via `scripts/normalize.py`).
- **Optional scheduled refresh**: `scripts/refresh.py` + Windows Task Scheduler, or cron / GitHub Actions.
- **Graceful fallback**: on fetch failure it falls back to the last cache, then to sample data (marked in the footer).

## Repository layout

```
radar-dashboard/
├─ SKILL.md                  # Claude Code Skill definition (triggers + workflow)
├─ config.json               # scheduled-refresh config (boards: pre_command / input / template / output)
├─ .github/workflows/pages.yml  # CI: fetch → render → deploy to GitHub Pages (every 2h)
├─ open_dashboard.bat        # open the hub page (Windows)
├─ refresh_and_open.bat      # refresh then open (Windows)
├─ references/               # data-schema.md / design-system.md / automation.md
├─ assets/                   # styles.css, wordcloud.js, templates, hub.html, catalogs, samples
├─ scripts/                  # render.py, normalize.py, fetch.py, refresh.py, setup/remove_task.ps1
└─ docs/screenshots/         # preview images
```

## Quick start

Requirements: **Python 3.8+** (standard library only, no `pip install`).

```bash
git clone https://github.com/3LISHENG1/radar-dashboard.git
cd radar-dashboard

# 1) Render with built-in sample data (offline, quick preview)
python scripts/render.py --template hot
python scripts/render.py --template intel

# 2) Or fetch fresh data then render
python scripts/fetch.py  --kind hot   --out radar-output/raw-hot.json
python scripts/fetch.py  --kind intel --out radar-output/raw-intel.json
python scripts/render.py --template hot   --data radar-output/raw-hot.json   --out radar-output/hot.html
python scripts/render.py --template intel --data radar-output/raw-intel.json --out radar-output/intel.html
```

Then open `radar-output/hot.html` or `radar-output/intel.html` in a browser.
To get a single page that switches between both boards, copy `assets/hub.html` to `radar-output/index.html` (on Windows just double-click `open_dashboard.bat`).

## Use as a Claude Code Skill

Put the whole folder under `~/.claude/skills/radar-dashboard/`, then ask Claude Code:

> generate a radar dashboard / hot radar / deal radar / word cloud dashboard / product ranking

Claude follows `SKILL.md`, builds data per `references/data-schema.md`, and calls `render.py`.

## Customize the data

- **Product list**: `assets/products-catalog.json` (used by hot; `{name, q, tag, desc}`).
- **Offer catalog**: `assets/offers-catalog.json` (used by intel; fields `category/tags/title/value/region/deadline/url/desc/conditions/warning`; set `featured: true` to pin to the spotlight).
- **Data contract**: `references/data-schema.md`.
- **Switch data source**: edit the board's `pre_command` in `config.json`, or feed your own JSON that matches the contract.

## Scheduled refresh (optional)

```bash
# Run the whole pipeline once (reads config.json)
python scripts/refresh.py

# Windows: register / remove a 2-hour scheduled task
powershell -NoProfile -File scripts/setup_task.ps1 -Hours 2
powershell -NoProfile -File scripts/remove_task.ps1
```

On non-Windows use cron; the repo also ships a **GitHub Actions** workflow (below), so no machine of yours needs to stay on.

## Live deployment (GitHub Pages)

`.github/workflows/pages.yml` runs **on every push and every 2 hours**, doing "fetch → render → deploy" to GitHub Pages:

👉 **https://3LISHENG1.github.io/radar-dashboard/**

- Pages source is **GitHub Actions** (Settings → Pages → Build and deployment → Source: **GitHub Actions**).
- In CI, hot defaults to **Hacker News** (`RADAR_HOT_SOURCE=hn`, public API, works on overseas runners); locally it still defaults to Bing.
- On fetch failure it falls back to sample data (marked in the footer) so the page is never empty.
- Note: GitHub disables scheduled workflows after 60 days of repository inactivity — just click **Run workflow** once to resume.

## Known limitations

- Hot radar's "Bing result counts" is a **search-popularity proxy**, not exact mention counts; full X/Twitter data needs a paid API.
- Intel radar quotas/offers are **subject to each vendor's official terms**; the built-in catalog is maintained manually and not guaranteed to be current.
- Fetching depends on the network; overseas sources (HN / some vendor sites) need access or a proxy (`config.json` `proxy` or `HTTPS_PROXY`).

## License

[MIT](LICENSE) © 2026 3LISHENG1

<div align="center">

# ✦ Aurora Analytics

**A modern, animated analytics dashboard for the desktop — built entirely in Python.**

Dark glassmorphism UI · real data from CSV · interactive charts · no browser required

[![Python](https://img.shields.io/badge/Python-3.9%2B-6c5ce7?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![CustomTkinter](https://img.shields.io/badge/UI-CustomTkinter-00d2d3?style=flat-square)](https://github.com/TomSchimansky/CustomTkinter)
[![Matplotlib](https://img.shields.io/badge/Charts-Matplotlib-ff6b6b?style=flat-square)](https://matplotlib.org/)
[![Download](https://img.shields.io/badge/Download-Windows%20.exe-feca57?style=flat-square&logo=windows&logoColor=white)](https://github.com/AMIRSTAR1382/Aurora-analize/releases/latest)
[![License](https://img.shields.io/badge/License-MIT-f2f4ff?style=flat-square)](LICENSE)

<br>

<img src="docs/demo.gif" alt="Aurora Analytics in action: metric cards counting up, a chart tooltip following the data, and switching between pages" width="900">

</div>

---

## Why Aurora?

Most Python desktop apps look like… Python desktop apps. Aurora is a portfolio project built to prove they don't have to: it takes the look and feel of a modern web dashboard — elevated cards, a cohesive color system, smooth motion — and renders it natively with CustomTkinter and Matplotlib.

It isn't just a pretty mock-up either. Point it at your own CSV exports and it becomes a working dashboard that updates itself as your data changes.

## ✨ Highlights

- 🎨 **Web-grade dark UI** — a hand-tuned navy-and-neon theme instead of default Tkinter styling.
- 📂 **Your data, live** — reads plain CSV files and reloads automatically within 2 seconds when they change.
- 🔢 **Animated metric cards** — values count up with a cubic ease-out; each card compares the last 7 days with the 7 before and colors the change by whether it's good news.
- 📈 **Interactive charts** — 30-day trends with dates and a hover tooltip, plus a traffic-sources donut that scales with the window.
- 🧭 **Four data pages** — Overview, Performance, Audience and Engagement, plus Settings.
- 🛡️ **Friendly errors** — a broken file shows exactly which file and line is wrong, while the last good data stays on screen.
- 🪟 **Ships as an app** — package it into a double-clickable Windows `.exe` with one command.

## 📸 Screenshots

| Overview | Performance |
|:---:|:---:|
| ![Overview page: revenue, users, conversion and session cards above a revenue trend chart with a tooltip and a traffic sources donut](docs/screenshots/overview.png) | ![Performance page: revenue, conversions, conversion rate and order value cards above revenue and conversion rate charts](docs/screenshots/performance.png) |
| **Audience** | **Engagement** |
| ![Audience page: active users, new users, sessions and sessions per user cards above an active users chart and a traffic sources donut](docs/screenshots/audience.png) | ![Engagement page: session length, pages per session, bounce rate and page views cards above session duration and bounce rate charts](docs/screenshots/engagement.png) |

## 🚀 Quick Start

```bash
git clone https://github.com/AMIRSTAR1382/Aurora-analize.git
cd Aurora-analize
pip install -r requirements.txt
python aurora_analytics_dashboard.py
```

The app opens with 60 days of sample data, so there's something to explore right away.

> **No Python?** Download `Aurora.exe` from the [latest release](https://github.com/AMIRSTAR1382/Aurora-analize/releases/latest) and double-click it.

## 🧭 What's Inside

| Page | Cards | Charts |
|---|---|---|
| **Overview** | Revenue · Active users · Conversion rate · Avg. session | Revenue trend · Traffic sources |
| **Performance** | Revenue · Conversions · Conversion rate · Avg. order value | Revenue trend · Conversion rate |
| **Audience** | Active users · New users · Sessions · Sessions per user | Active users · Traffic sources |
| **Engagement** | Avg. session · Pages per session · Bounce rate · Page views | Session duration · Bounce rate |
| **Settings** | Your display name · Data source details | — |

## 📊 Bring Your Own Data

Everything on screen comes from three files in the `data/` folder. Replace them with exports from Excel, Google Sheets or your analytics tool — keep the column names and Aurora does the rest.

| File | What it holds |
|---|---|
| `data/daily.csv` | One row per day (at least 14 days) |
| `data/traffic_sources.csv` | Sessions per traffic source |
| `data/settings.json` | Your display name, saved from the Settings page |

<details>
<summary><b>CSV format details</b></summary>
<br>

**`daily.csv`** — dates as `YYYY-MM-DD`, all numbers 0 or more:

```csv
date,revenue,active_users,new_users,sessions,conversions,avg_session_min,pages_per_session,bounce_rate
2026-11-29,1662.62,1223,338,1929,82,3.18,4.04,40.3
2026-11-30,1942.98,1346,359,2142,92,3.5,4.31,41.3
```

| Column | Meaning |
|---|---|
| `revenue` | Revenue for the day |
| `active_users` | Users active that day |
| `new_users` | First-time users |
| `sessions` | Sessions |
| `conversions` | Orders or other conversions |
| `avg_session_min` | Average session length, in minutes |
| `pages_per_session` | Average pages viewed per session |
| `bounce_rate` | Share of single-page sessions, in percent |

**`traffic_sources.csv`**:

```csv
source,sessions
Organic,23940
Social,17010
```

Cards compare the last 7 days with the 7 days before; charts show the last 30 days.

</details>

## 🏗️ How It Works

```mermaid
flowchart LR
    A["data/*.csv"] -->|read and validate| B["load_data()"]
    B --> C["metrics<br/>7-day cards, 30-day trends"]
    C --> D["pages<br/>cards + charts"]
    E["file watcher<br/>every 2 s"] -.->|file changed| B
```

- **Data layer** — parses and validates the CSVs, rejecting bad rows with a message that names the file and line.
- **Metrics** — small pure functions (totals, averages, weighted rates, week-over-week change), covered by unit tests.
- **Pages** — each page is a short function that composes the same building blocks: `MetricCard`, `LineChartPanel` and `DonutPanel`.

The whole app lives in one readable file, so you can follow it end to end.

## 🪟 Windows App

Grab **`Aurora.exe`** from the [latest release](https://github.com/AMIRSTAR1382/Aurora-analize/releases/latest) — a single file, no Python needed. On first run it creates a `data` folder next to itself with the sample data; replace those CSVs with your own and the dashboard picks them up.

To build it yourself:

```bash
pip install pyinstaller
python -m PyInstaller --noconfirm --onefile --windowed --name Aurora --collect-data customtkinter --add-data "data/daily.csv;data" --add-data "data/traffic_sources.csv;data" aurora_analytics_dashboard.py
```

The app is written to `dist/Aurora.exe`.

## 🧪 Tests

```bash
python -m unittest
```

Covers CSV loading (missing columns, bad values, clear error messages) and the card math.

## 📁 Project Structure

```
Aurora-analize/
├── aurora_analytics_dashboard.py   # the app: data, metrics, UI components and pages
├── test_aurora_data.py             # unit tests
├── data/                           # sample CSVs and settings
├── docs/                           # demo GIF and screenshots
├── requirements.txt
└── LICENSE
```

## 🎨 Design Notes

The look is modeled on modern web dashboards: elevated cards on a deep background, one accent color per data category, and motion that explains rather than decorates.

| Role | Color |
|---|---|
| Background | ![#0b0f19](https://img.shields.io/badge/%230b0f19-0b0f19?style=flat-square) |
| Cards | ![#121826](https://img.shields.io/badge/%23121826-121826?style=flat-square) |
| Accents | ![#6c5ce7](https://img.shields.io/badge/%236c5ce7-6c5ce7?style=flat-square) ![#00d2d3](https://img.shields.io/badge/%2300d2d3-00d2d3?style=flat-square) ![#ff6b6b](https://img.shields.io/badge/%23ff6b6b-ff6b6b?style=flat-square) ![#feca57](https://img.shields.io/badge/%23feca57-feca57?style=flat-square) |

- **Motion** — numbers count up with easing instead of snapping into place; charts redraw only when the data or the hovered day changes.
- **Typography** — a clear hierarchy of muted labels, large bold values and small color-coded deltas.
- **Retheming** — every color is a constant at the top of the file, so a new theme is a one-place edit.

## 🔧 Make It Yours

- **Use your own data** — drop your CSVs into `data/`.
- **Add a page** — write a function like `overview_page`, register it in `PAGES` and add it to the sidebar.
- **Change the theme** — edit the color constants (`BG`, `CARD_BG`, `ACCENT`, …).

## 👤 Author

Built by **Amirali** — [@AMIRSTAR1382](https://github.com/AMIRSTAR1382)

## 📄 License

Released under the [MIT License](LICENSE) — free to use, modify and build on.

---

<div align="center">

Built with Python 🐍 — frontend-grade UI/UX, translated into native desktop software.

</div>

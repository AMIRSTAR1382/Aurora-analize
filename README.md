# ✦ Aurora Analytics

A modern, animated analytics dashboard for the desktop — built entirely in Python.

Aurora Analytics is a UI-focused portfolio project that shows how far a Python desktop app can be pushed visually: a dark glassmorphism-inspired interface, smooth micro-interactions, and data-driven charts, all running natively with no browser or web stack involved.

![Python](https://img.shields.io/badge/Python-3.9%2B-6c5ce7?style=flat-square&logo=python&logoColor=white)
![CustomTkinter](https://img.shields.io/badge/UI-CustomTkinter-00d2d3?style=flat-square)
![Matplotlib](https://img.shields.io/badge/Charts-Matplotlib-ff6b6b?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-f2f4ff?style=flat-square)

---

## ✨ Features

- **Modern dark UI** — a custom-built dark theme with a cohesive color system (deep navy background, purple/cyan accent palette) instead of default Tkinter styling.
- **Real data from CSV files** — every number comes from the files in `data/`. Edit or replace them and the dashboard reloads within 2 seconds. A broken file shows a clear message (file and line) while the last good data stays on screen.
- **Animated metric cards** — key stats count up from 0 with an eased (cubic ease-out) animation. Each card compares the last 7 days with the 7 days before, colored by whether the change is good news (a rising bounce rate shows red).
- **Interactive charts** — 30-day line charts with dates and a hover tooltip, plus a traffic-sources donut that resizes with the window.
- **Four data pages** — Overview, Performance, Audience and Engagement, plus a Settings page for your display name and data source.
- **Live clock** — a real-time header clock that ticks on the second.
- **Responsive layout** — built on a grid system that adapts to window resizing.

## 🖥️ Tech Stack

| Layer | Library |
|---|---|
| UI framework | [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) (built on Tkinter) |
| Charts | [Matplotlib](https://matplotlib.org/) (embedded via `FigureCanvasTkAgg`) |
| Language | Python 3.9+ |

No web framework, no Electron, no browser runtime — just native Python rendering a polished, animated GUI.

## 📦 Installation

```bash
# Clone the repository
git clone https://github.com/<your-username>/aurora-analytics.git
cd aurora-analytics

# Install dependencies
pip install -r requirements.txt

# Run the app
python aurora_analytics_dashboard.py
```

## 🚀 Usage

The dashboard opens at `1180x720` (resizable, min `1000x640`) with the Overview page. Use the sidebar to switch pages:

| Page | Cards | Charts |
|---|---|---|
| Overview | Revenue, active users, conversion rate, avg. session | Revenue trend, traffic sources |
| Performance | Revenue, conversions, conversion rate, avg. order value | Revenue trend, conversion rate |
| Audience | Active users, new users, sessions, sessions per user | Active users, traffic sources |
| Engagement | Avg. session, pages per session, bounce rate, page views | Session duration, bounce rate |
| Settings | Display name, data source details | — |

Hover over a line chart to see the exact value for each day.

## 📊 Data Files

The app reads three files from the `data/` folder next to it. The repository ships sample data so it works out of the box — replace it with your own exports from Excel, Google Sheets or any other tool.

**`data/daily.csv`** — one row per day, at least 14 days, dates as `YYYY-MM-DD`, numbers 0 or more:

| Column | Meaning |
|---|---|
| `date` | The day |
| `revenue` | Revenue for the day |
| `active_users` | Users active that day |
| `new_users` | First-time users |
| `sessions` | Sessions |
| `conversions` | Orders or other conversions |
| `avg_session_min` | Average session length, in minutes |
| `pages_per_session` | Average pages viewed per session |
| `bounce_rate` | Share of single-page sessions, in percent |

Cards use the last 7 days compared with the 7 days before; charts show the last 30 days.

**`data/traffic_sources.csv`** — columns `source,sessions`, one row per source.

**`data/settings.json`** — `{"display_name": "..."}`, written by the Settings page.

## 🧪 Tests

```bash
python -m unittest
```

The tests cover the CSV loading (missing columns, bad values, error messages) and the card math.

## 🪟 Build a Windows App

```bash
pip install pyinstaller
python -m PyInstaller --noconfirm --windowed --name Aurora --collect-data customtkinter aurora_analytics_dashboard.py
```

Then copy the `data` folder into `dist/Aurora/` and run `dist/Aurora/Aurora.exe`. The app reads `data/` next to the `.exe`, so you can update those CSV files without rebuilding.

## 📁 Project Structure

```
aurora-analytics/
├── aurora_analytics_dashboard.py  # Single-file application (data, UI, charts, pages)
├── test_aurora_data.py            # Tests for CSV loading and metrics
├── data/                          # CSV data and settings read by the app
├── requirements.txt
├── LICENSE
└── README.md
```

The app intentionally lives in one file to keep it easy to read end-to-end — ideal as a reference or portfolio piece.

## 🎨 Design Notes

The color system and component structure (cards, sidebar, elevated panels, subtle hover states) are modeled after modern web dashboard conventions — the goal was to prove that Python UI work doesn't have to look like a Python UI. Key choices:

- **Color palette:** `#0b0f19` background, `#121826` surface cards, with `#6c5ce7` / `#00d2d3` / `#ff6b6b` / `#feca57` as accent colors for data categories.
- **Motion:** all numeric counters use eased animation rather than instant text updates; charts only redraw when the data or the hovered day changes.
- **Typography:** a clear hierarchy between labels (muted, small, uppercase-adjacent tone), values (large, bold), and deltas (color-coded, small-caps feel).

## 🔧 Customization

- **Use your own data** — replace the files in `data/` with your own, keeping the same column names.
- **Add a page** — write a function like `overview_page`, add it to `PAGES`, and add a matching item to the sidebar.
- **Retheme** — all colors are defined as constants at the top of the file (`BG`, `CARD_BG`, `ACCENT`, etc.), so a full re-theme is a one-place edit.

## 📄 License

MIT — see [LICENSE](LICENSE). Free to use, modify, and build on for your own projects.

---

<p align="center">Built with Python 🐍 — showcasing frontend-grade UI/UX design translated into native desktop software.</p>

# ✦ Aurora Analytics

A modern, animated analytics dashboard for the desktop — built entirely in Python.

Aurora Analytics is a UI-focused portfolio project that shows how far a Python desktop app can be pushed visually: a dark glassmorphism-inspired interface, smooth micro-interactions, and live-updating charts, all running natively with no browser or web stack involved.

![Python](https://img.shields.io/badge/Python-3.9%2B-6c5ce7?style=flat-square&logo=python&logoColor=white)
![CustomTkinter](https://img.shields.io/badge/UI-CustomTkinter-00d2d3?style=flat-square)
![Matplotlib](https://img.shields.io/badge/Charts-Matplotlib-ff6b6b?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-f2f4ff?style=flat-square)

---

## ✨ Features

- **Modern dark UI** — a custom-built dark theme with a cohesive color system (deep navy background, purple/cyan accent palette) instead of default Tkinter styling.
- **Animated metric cards** — key stats count up from 0 with an eased (cubic ease-out) animation on load, each with a color-coded accent bar and week-over-week delta indicator.
- **Live-streaming line chart** — the revenue trend chart pushes a new data point every ~1.4 seconds, simulating a real-time analytics feed with a smooth gradient fill.
- **Interactive donut chart** — a traffic-sources breakdown with a clean center label and matching legend.
- **Custom sidebar navigation** — icon + label nav items with active-state highlighting and hover feedback.
- **Live clock** — a real-time header clock that ticks every second.
- **Fully responsive layout** — built on a grid system that adapts to window resizing.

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
pip install customtkinter matplotlib

# Run the app
python dashboard.py
```

## 🚀 Usage

Launch the app with:

```bash
python dashboard.py
```

The dashboard opens at `1180x720` (resizable, min `1000x640`) and starts animating immediately — metric cards count up, the revenue chart begins streaming, and the clock starts ticking. Click any sidebar item to switch the active navigation state.

## 📁 Project Structure

```
aurora-analytics/
├── dashboard.py     # Single-file application (UI, charts, animation logic)
└── README.md
```

The entire app intentionally lives in one file to keep it easy to read end-to-end — ideal as a reference or portfolio piece.

## 🎨 Design Notes

The color system and component structure (cards, sidebar, elevated panels, subtle hover states) are modeled after modern web dashboard conventions — the goal was to prove that Python UI work doesn't have to look like a Python UI. Key choices:

- **Color palette:** `#0b0f19` background, `#121826` surface cards, with `#6c5ce7` / `#00d2d3` / `#ff6b6b` / `#feca57` as accent colors for data categories.
- **Motion:** all numeric counters use eased animation rather than instant text updates, and the line chart uses a rolling-window update instead of a full redraw-from-scratch feel.
- **Typography:** a clear hierarchy between labels (muted, small, uppercase-adjacent tone), values (large, bold), and deltas (color-coded, small-caps feel).

## 🔧 Customization

- **Swap in real data** — replace the `random`-generated values in `MetricCard`, `ChartPanel`, and `DonutPanel` with data from your own API, database, or CSV source.
- **Add pages** — the sidebar's `select()` method is ready to be wired up to swap the main content frame for additional views (Performance, Audience, Engagement, Settings).
- **Retheme** — all colors are defined as constants at the top of the file (`BG`, `CARD_BG`, `ACCENT`, etc.), so a full re-theme is a one-place edit.

## 📄 License

MIT — free to use, modify, and build on for your own projects.

---

<p align="center">Built with Python 🐍 — showcasing frontend-grade UI/UX design translated into native desktop software.</p>

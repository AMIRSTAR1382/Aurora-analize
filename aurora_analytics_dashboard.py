"""
Aurora Analytics — A modern, animated desktop dashboard built with Python.

A portfolio-grade example combining a dark, glassy UI (CustomTkinter) with
data-driven charts (Matplotlib) and smooth micro-interactions — the kind
of visual polish frontend/UI developers bring to Python.

The numbers come from the CSV files in data/, and the dashboard reloads
them automatically when they change.

Run:
    pip install -r requirements.txt
    python aurora_analytics_dashboard.py
"""

import csv
import json
import math
import shutil
import sys
from datetime import date, datetime
from pathlib import Path

import customtkinter as ctk
import matplotlib
import matplotlib.dates as mdates
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ---------------------------------------------------------------------------
# THEME
# ---------------------------------------------------------------------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

BG = "#0b0f19"
CARD_BG = "#121826"
CARD_BG_HOVER = "#161f33"
ACCENT = "#6c5ce7"
ACCENT_HOVER = "#7d6ff0"
ACCENT_2 = "#00d2d3"
ACCENT_3 = "#ff6b6b"
ACCENT_4 = "#feca57"
POSITIVE = "#2ecc71"
TEXT_MAIN = "#f2f4ff"
TEXT_SUB = "#7d8aa8"
GRID_COLOR = "#1c2438"
PALETTE = (ACCENT, ACCENT_2, ACCENT_3, ACCENT_4)

matplotlib.rcParams.update({
    "figure.facecolor": CARD_BG,
    "axes.facecolor": CARD_BG,
    "axes.edgecolor": GRID_COLOR,
    "axes.labelcolor": TEXT_SUB,
    "xtick.color": TEXT_SUB,
    "ytick.color": TEXT_SUB,
    "text.color": TEXT_MAIN,
    "grid.color": GRID_COLOR,
    "font.size": 9,
})


# ---------------------------------------------------------------------------
# DATA — CSV files in data/, next to this script (or next to Aurora.exe)
# ---------------------------------------------------------------------------
APP_DIR = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
BUNDLE_DIR = Path(getattr(sys, "_MEIPASS", APP_DIR))  # where PyInstaller unpacks the files bundled into Aurora.exe


def ensure_data_dir(app_dir, bundle_dir):
    """data/ next to the app; the single-file .exe creates it from its bundled sample data on first run."""
    folder, bundled = app_dir / "data", bundle_dir / "data"
    if not folder.exists() and bundled.is_dir() and bundled != folder:
        try:
            shutil.copytree(bundled, folder)
        except OSError:
            return bundled  # can't write next to the .exe: show the sample data read-only
    return folder


DATA_DIR = ensure_data_dir(APP_DIR, BUNDLE_DIR)
DAILY_FILE = "daily.csv"
SOURCES_FILE = "traffic_sources.csv"
SETTINGS_FILE = "settings.json"
DAILY_COLUMNS = ("revenue", "active_users", "new_users", "sessions", "conversions",
                 "avg_session_min", "pages_per_session", "bounce_rate")
RELOAD_MS = 2000


class DataError(Exception):
    """A data file is missing or malformed; the message names the file and line."""


def _rows(path, columns):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = set(columns) - set(reader.fieldnames or [])
        if missing:
            raise DataError(f"{path.name}: missing column(s) {', '.join(sorted(missing))}")
        return list(enumerate(reader, start=2))  # start=2: line 1 is the header


def _number(row, column):
    value = float(row[column])
    if not (math.isfinite(value) and value >= 0):
        raise ValueError(f"{column} must be a number of 0 or more, got {row[column]!r}")
    return value


def load_daily(path):
    days = []
    for line, row in _rows(path, ("date", *DAILY_COLUMNS)):
        try:
            values = {column: _number(row, column) for column in DAILY_COLUMNS}
            days.append({"date": date.fromisoformat(row["date"].strip()), **values})
        except (ValueError, TypeError, AttributeError) as e:
            raise DataError(f"{path.name} line {line}: {e}") from None
    if len(days) < 14:
        raise DataError(f"{path.name}: needs at least 14 days of data, found {len(days)}")
    return sorted(days, key=lambda day: day["date"])


def load_sources(path):
    sources = []
    for line, row in _rows(path, ("source", "sessions")):
        try:
            sources.append(((row["source"] or "").strip() or "Unknown", _number(row, "sessions")))
        except (ValueError, TypeError) as e:
            raise DataError(f"{path.name} line {line}: {e}") from None
    if sum(sessions for _, sessions in sources) <= 0:
        raise DataError(f"{path.name}: needs at least one source with sessions above 0")
    return sources


def load_data(folder=None):
    folder = folder or DATA_DIR
    try:
        return {"daily": load_daily(folder / DAILY_FILE), "sources": load_sources(folder / SOURCES_FILE)}
    except (OSError, csv.Error, UnicodeDecodeError) as e:
        raise DataError(f"can't read data file: {e}") from None


def data_stamp(folder=None):
    """Changes whenever a data file is edited, replaced or removed."""
    folder = folder or DATA_DIR
    stamp = []
    for name in (DAILY_FILE, SOURCES_FILE):
        try:
            info = (folder / name).stat()
            stamp.append((info.st_mtime_ns, info.st_size))
        except OSError:
            stamp.append(None)
    return tuple(stamp)


def load_settings():
    try:
        settings = json.loads((DATA_DIR / SETTINGS_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return settings if isinstance(settings, dict) else {}


# ---------------------------------------------------------------------------
# METRICS — cards compare the last 7 days with the 7 days before
# ---------------------------------------------------------------------------
def ratio(a, b):
    return a / b if b else 0.0


def total(days, column):
    return sum(day[column] for day in days)


def revenue(days):
    return total(days, "revenue")


def daily_users(days):
    return ratio(total(days, "active_users"), len(days))


def conversion_rate(days):
    return ratio(total(days, "conversions"), total(days, "sessions")) * 100


def per_session(column):
    """Average of a per-session metric, weighted by each day's sessions."""
    return lambda days: ratio(sum(day[column] * day["sessions"] for day in days), total(days, "sessions"))


def change(current, previous):
    return ratio(current - previous, previous) * 100


def kpi(daily, title, metric, color, decimals=0, suffix="", good_when_up=True):
    current, previous = metric(daily[-7:]), metric(daily[-14:-7])
    return dict(title=title, value=round(current, decimals), delta=change(current, previous),
                color=color, decimals=decimals, suffix=suffix, good_when_up=good_when_up)


# ---------------------------------------------------------------------------
# ANIMATED METRIC CARD
# ---------------------------------------------------------------------------
class MetricCard(ctk.CTkFrame):
    def __init__(self, master, title, value, delta, color, decimals=0, suffix="",
                 good_when_up=True, **kwargs):
        super().__init__(master, fg_color=CARD_BG, corner_radius=18, **kwargs)
        self.target_value = value
        self.current_value = 0
        self.color = color
        self.decimals = decimals
        self.suffix = suffix
        self._anim = None

        self.grid_columnconfigure(0, weight=1)

        bar = ctk.CTkFrame(self, width=4, fg_color=color, corner_radius=4)
        bar.place(x=0, y=14, relheight=0.7)

        self.title_lbl = ctk.CTkLabel(
            self, text=title, text_color=TEXT_SUB,
            font=ctk.CTkFont(size=13, weight="normal"), anchor="w"
        )
        self.title_lbl.grid(row=0, column=0, sticky="w", padx=(24, 16), pady=(18, 0))

        self.value_lbl = ctk.CTkLabel(
            self, text="0", text_color=TEXT_MAIN,
            font=ctk.CTkFont(size=30, weight="bold"), anchor="w"
        )
        self.value_lbl.grid(row=1, column=0, sticky="w", padx=(24, 16), pady=(2, 0))

        # green when the change is good news (a rising bounce rate is not)
        delta_color = POSITIVE if (delta >= 0) == good_when_up else ACCENT_3
        arrow = "▲" if delta >= 0 else "▼"
        self.delta_lbl = ctk.CTkLabel(
            self, text=f"{arrow} {abs(delta):.1f}%  vs last week", text_color=delta_color,
            font=ctk.CTkFont(size=12, weight="bold"), anchor="w"
        )
        self.delta_lbl.grid(row=2, column=0, sticky="w", padx=(24, 16), pady=(4, 18))

        for w in (self, self.title_lbl, self.value_lbl, self.delta_lbl):
            w.bind("<Enter>", lambda e: self.configure(fg_color=CARD_BG_HOVER))
            w.bind("<Leave>", self._on_leave)

        self.animate_value()

    def _on_leave(self, _event):
        # <Leave> also fires when the pointer moves onto a label inside the card
        under = self.winfo_containing(*self.winfo_pointerxy())
        if under is None or not str(under).startswith(str(self) + "."):
            self.configure(fg_color=CARD_BG)

    def animate_value(self, step=0, steps=30):
        progress = step / steps
        eased = 1 - (1 - progress) ** 3  # ease-out cubic
        self.current_value = self.target_value * eased
        self.value_lbl.configure(text=f"{self.current_value:,.{self.decimals}f}{self.suffix}")
        self._anim = self.after(16, lambda: self.animate_value(step + 1, steps)) if step < steps else None

    def destroy(self):
        if self._anim:
            self.after_cancel(self._anim)  # switching pages can destroy a card mid-animation
        super().destroy()


# ---------------------------------------------------------------------------
# SIDEBAR NAV
# ---------------------------------------------------------------------------
class Sidebar(ctk.CTkFrame):
    def __init__(self, master, on_select, **kwargs):
        super().__init__(master, fg_color=CARD_BG, corner_radius=0, **kwargs)
        self.on_select = on_select

        logo_frame = ctk.CTkFrame(self, fg_color="transparent")
        logo_frame.pack(fill="x", padx=24, pady=(28, 36))

        ctk.CTkLabel(
            logo_frame, text="✦ Aurora", text_color=TEXT_MAIN,
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(anchor="w")
        ctk.CTkLabel(
            logo_frame, text="Analytics Suite", text_color=TEXT_SUB,
            font=ctk.CTkFont(size=12)
        ).pack(anchor="w")

        items = [
            ("📊", "Overview", True),
            ("📈", "Performance", False),
            ("👥", "Audience", False),
            ("💬", "Engagement", False),
            ("⚙️", "Settings", False),
        ]

        self.buttons = []
        for icon, label, active in items:
            btn = ctk.CTkButton(
                self, text=f"  {icon}   {label}", anchor="w",
                fg_color=ACCENT if active else "transparent",
                hover_color="#1e2842",
                text_color=TEXT_MAIN if active else TEXT_SUB,
                font=ctk.CTkFont(size=13, weight="bold" if active else "normal"),
                corner_radius=10, height=42,
                command=lambda l=label: self.select(l)
            )
            btn.pack(fill="x", padx=16, pady=4)
            self.buttons.append((btn, label))

        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(side="bottom", fill="x", padx=20, pady=24)
        ctk.CTkLabel(
            footer, text="Built with Python 🐍", text_color=TEXT_SUB,
            font=ctk.CTkFont(size=11)
        ).pack(anchor="w")

    def select(self, label):
        for btn, name in self.buttons:
            if name == label:
                btn.configure(fg_color=ACCENT, text_color=TEXT_MAIN,
                              font=ctk.CTkFont(size=13, weight="bold"))
            else:
                btn.configure(fg_color="transparent", text_color=TEXT_SUB,
                              font=ctk.CTkFont(size=13, weight="normal"))
        self.on_select(label)


def section_title(master, text):
    ctk.CTkLabel(
        master, text=text, text_color=TEXT_MAIN,
        font=ctk.CTkFont(size=16, weight="bold"), anchor="w"
    ).pack(fill="x", padx=24, pady=(20, 0))


# ---------------------------------------------------------------------------
# LINE CHART PANEL
# ---------------------------------------------------------------------------
class LineChartPanel(ctk.CTkFrame):
    """One daily metric over time, with dates on the x-axis and a hover tooltip."""

    def __init__(self, master, title, dates, values, color, fmt, width=6.3, **kwargs):
        super().__init__(master, fg_color=CARD_BG, corner_radius=18, **kwargs)
        self.dates, self.values, self.fmt = dates, values, fmt
        self.xs = mdates.date2num(dates)
        self._tip_i = None

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 0))
        ctk.CTkLabel(
            header, text=title, text_color=TEXT_MAIN,
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(side="left")
        ctk.CTkLabel(
            header, text=f"Last {len(dates)} days", text_color=TEXT_SUB,
            font=ctk.CTkFont(size=12)
        ).pack(side="right")

        # Figure, not pyplot: pyplot keeps hidden Tk windows alive and the app never exits on close
        self.fig = Figure(figsize=(width, 3.1), dpi=100, layout="constrained")
        self.ax = ax = self.fig.add_subplot()
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=16, pady=12)

        low, high = min(values), max(values)
        pad = (high - low) * 0.15 or abs(high) * 0.1 or 1
        ax.plot(dates, values, color=color, linewidth=2.2, zorder=3)
        ax.fill_between(dates, values, low - pad * 0.6, color=color, alpha=0.12, zorder=2)
        ax.scatter([dates[-1]], [values[-1]], color=color, s=40, zorder=4)
        ax.set_ylim(low - pad, high + pad)
        ax.xaxis.set_major_locator(mdates.AutoDateLocator(minticks=3, maxticks=6))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
        ax.grid(True, linewidth=0.4, alpha=0.5)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        for spine in ("left", "bottom"):
            ax.spines[spine].set_color(GRID_COLOR)

        self.hover_dot, = ax.plot([], [], "o", color=color, markersize=7, zorder=5, visible=False)
        self.tip = ax.annotate(
            "", xy=(0, 0), xytext=(0, 12), textcoords="offset points", color=TEXT_MAIN,
            fontsize=9, zorder=6, visible=False,
            bbox=dict(boxstyle="round,pad=0.4", fc=CARD_BG_HOVER, ec=GRID_COLOR),
        )
        self.tip.set_in_layout(False)  # the tooltip must not resize the chart
        self.canvas.mpl_connect("motion_notify_event", self._on_move)
        self.canvas.mpl_connect("figure_leave_event", lambda _e: self._show_tip(None))
        self.canvas.draw()

    def _on_move(self, event):
        i = None
        if event.inaxes is self.ax and event.xdata is not None:
            i = min(range(len(self.xs)), key=lambda k: abs(self.xs[k] - event.xdata))
        self._show_tip(i)

    def _show_tip(self, i):
        if i == self._tip_i:
            return  # redraw only when the hovered day changes
        self._tip_i = i
        self.hover_dot.set_visible(i is not None)
        self.tip.set_visible(i is not None)
        if i is not None:
            n = len(self.values)
            self.hover_dot.set_data([self.xs[i]], [self.values[i]])
            self.tip.xy = (self.xs[i], self.values[i])
            self.tip.set_text(f"{self.dates[i]:%d %b}  ·  {self.fmt.format(self.values[i])}")
            self.tip.set_ha("right" if i > n * 0.75 else "left" if i < n * 0.25 else "center")
        self.canvas.draw_idle()


# ---------------------------------------------------------------------------
# DONUT PANEL
# ---------------------------------------------------------------------------
class DonutPanel(ctk.CTkFrame):
    def __init__(self, master, sources, **kwargs):
        super().__init__(master, fg_color=CARD_BG, corner_radius=18, **kwargs)
        section_title(self, "Traffic Sources")

        labels = [name for name, _ in sources]
        sizes = [sessions for _, sessions in sources]
        all_sessions = sum(sizes)
        colors = [PALETTE[i % len(PALETTE)] for i in range(len(sources))]

        legend = ctk.CTkFrame(self, fg_color="transparent")
        legend.pack(side="bottom", fill="x", padx=24, pady=(0, 18))
        for label, size, color in zip(labels, sizes, colors):
            row = ctk.CTkFrame(legend, fg_color="transparent")
            row.pack(fill="x", pady=2)
            dot = ctk.CTkFrame(row, width=8, height=8, fg_color=color, corner_radius=4)
            dot.pack(side="left", padx=(0, 8))
            ctk.CTkLabel(row, text=label, text_color=TEXT_SUB,
                         font=ctk.CTkFont(size=11)).pack(side="left")
            ctk.CTkLabel(row, text=f"{size / all_sessions:.0%}", text_color=TEXT_MAIN,
                         font=ctk.CTkFont(size=11, weight="bold")).pack(side="right")

        self.fig = Figure(figsize=(3.0, 3.1), dpi=100)
        self.ax = self.fig.add_subplot()
        self.fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
        self.ax.pie(
            sizes, colors=colors, startangle=90,
            wedgeprops=dict(width=0.38, edgecolor=CARD_BG, linewidth=3)
        )
        self.ax.text(0, 0.05, f"{all_sessions:,.0f}", ha="center", va="center",
                     color=TEXT_MAIN, fontsize=15, fontweight="bold")
        self.ax.text(0, -0.15, "Sessions", ha="center", va="center",
                     color=TEXT_SUB, fontsize=8)

        canvas = FigureCanvasTkAgg(self.fig, master=self)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=12, pady=(4, 4))
        canvas.draw()


# ---------------------------------------------------------------------------
# PAGES — a row of four cards, then a row of charts spanning four columns
# ---------------------------------------------------------------------------
def line_chart(title, daily, value, color, fmt, span):
    days = daily[-30:]
    dates = [day["date"] for day in days]
    values = [value(day) if callable(value) else day[value] for day in days]
    return (lambda page: LineChartPanel(page, title, dates, values, color, fmt, width=2.1 * span), span)


def donut(data):
    return (lambda page: DonutPanel(page, data["sources"]), 1)


def build_page(page, cards, charts):
    page.grid_columnconfigure((0, 1, 2, 3), weight=1)
    page.grid_rowconfigure(1, weight=1)
    for i, card in enumerate(cards):
        MetricCard(page, **card).grid(row=0, column=i, sticky="nsew",
                                      padx=(0 if i == 0 else 10, 0), pady=(0, 20))
    column = 0
    for make, span in charts:
        make(page).grid(row=1, column=column, columnspan=span, sticky="nsew",
                        padx=(0 if column == 0 else 10, 0))
        column += span


def overview_page(page, data):
    d = data["daily"]
    build_page(page, [
        kpi(d, "Total Revenue", revenue, ACCENT),
        kpi(d, "Active Users", daily_users, ACCENT_2),
        kpi(d, "Conversion Rate", conversion_rate, ACCENT_3, decimals=1, suffix="%"),
        kpi(d, "Avg. Session", per_session("avg_session_min"), ACCENT_4, decimals=1, suffix=" min"),
    ], [
        line_chart("Revenue Trend", d, "revenue", ACCENT_2, "{:,.0f}", span=3),
        donut(data),
    ])


def performance_page(page, data):
    d = data["daily"]
    build_page(page, [
        kpi(d, "Total Revenue", revenue, ACCENT),
        kpi(d, "Conversions", lambda days: total(days, "conversions"), ACCENT_2),
        kpi(d, "Conversion Rate", conversion_rate, ACCENT_3, decimals=1, suffix="%"),
        kpi(d, "Avg. Order Value", lambda days: ratio(revenue(days), total(days, "conversions")),
            ACCENT_4, decimals=1),
    ], [
        line_chart("Revenue Trend", d, "revenue", ACCENT_2, "{:,.0f}", span=2),
        line_chart("Conversion Rate", d, lambda day: conversion_rate([day]), ACCENT_3, "{:.1f}%", span=2),
    ])


def audience_page(page, data):
    d = data["daily"]
    build_page(page, [
        kpi(d, "Active Users", daily_users, ACCENT_2),
        kpi(d, "New Users", lambda days: total(days, "new_users"), ACCENT),
        kpi(d, "Sessions", lambda days: total(days, "sessions"), ACCENT_3),
        kpi(d, "Sessions / User", lambda days: ratio(total(days, "sessions"), total(days, "active_users")),
            ACCENT_4, decimals=2),
    ], [
        line_chart("Active Users", d, "active_users", ACCENT_2, "{:,.0f}", span=3),
        donut(data),
    ])


def engagement_page(page, data):
    d = data["daily"]
    build_page(page, [
        kpi(d, "Avg. Session", per_session("avg_session_min"), ACCENT_4, decimals=1, suffix=" min"),
        kpi(d, "Pages / Session", per_session("pages_per_session"), ACCENT_2, decimals=1),
        kpi(d, "Bounce Rate", per_session("bounce_rate"), ACCENT_3, decimals=1, suffix="%",
            good_when_up=False),
        kpi(d, "Page Views", lambda days: sum(day["sessions"] * day["pages_per_session"] for day in days),
            ACCENT),
    ], [
        line_chart("Session Duration", d, "avg_session_min", ACCENT_4, "{:.1f} min", span=2),
        line_chart("Bounce Rate", d, "bounce_rate", ACCENT_3, "{:.1f}%", span=2),
    ])


def settings_page(page, app):
    page.grid_columnconfigure((0, 1), weight=1)

    profile = ctk.CTkFrame(page, fg_color=CARD_BG, corner_radius=18)
    profile.grid(row=0, column=0, sticky="new", padx=(0, 10))
    section_title(profile, "Profile")
    ctk.CTkLabel(profile, text="Display name", text_color=TEXT_SUB,
                 font=ctk.CTkFont(size=12), anchor="w").pack(fill="x", padx=24, pady=(14, 4))
    entry = ctk.CTkEntry(profile, height=38, corner_radius=10, fg_color=BG,
                         border_color=GRID_COLOR, text_color=TEXT_MAIN)
    entry.insert(0, app.settings.get("display_name", ""))
    entry.pack(fill="x", padx=24)
    status = ctk.CTkLabel(profile, text="", font=ctk.CTkFont(size=12), anchor="w")

    def save(_event=None):
        try:
            app.save_display_name(entry.get().strip()[:40])
            status.configure(text="Saved", text_color=POSITIVE)
        except OSError as e:
            status.configure(text=f"Couldn't save: {e}", text_color=ACCENT_3)

    entry.bind("<Return>", save)
    ctk.CTkButton(
        profile, text="Save", fg_color=ACCENT, hover_color=ACCENT_HOVER, text_color=TEXT_MAIN,
        font=ctk.CTkFont(size=13, weight="bold"), corner_radius=10, height=38, command=save
    ).pack(anchor="w", padx=24, pady=(14, 0))
    status.pack(fill="x", padx=24, pady=(6, 18))

    source = ctk.CTkFrame(page, fg_color=CARD_BG, corner_radius=18)
    source.grid(row=0, column=1, sticky="new")
    section_title(source, "Data Source")
    rows = [("Folder", str(DATA_DIR))]
    if app.data:
        d = app.data["daily"]
        rows += [
            ("Daily metrics", f"{DAILY_FILE}  ·  {len(d)} days  ·  "
                              f"{d[0]['date']:%d %b %Y} – {d[-1]['date']:%d %b %Y}"),
            ("Traffic sources", f"{SOURCES_FILE}  ·  {len(app.data['sources'])} sources"),
            ("Last loaded", f"{app.loaded_at:%H:%M:%S}"),
        ]
    else:
        rows.append(("Status", "No data loaded"))
    for label, value in rows:
        row = ctk.CTkFrame(source, fg_color="transparent")
        row.pack(fill="x", padx=24, pady=(10, 0))
        ctk.CTkLabel(row, text=label, text_color=TEXT_SUB, font=ctk.CTkFont(size=12),
                     width=120, anchor="w").pack(side="left", anchor="n")
        ctk.CTkLabel(row, text=value, text_color=TEXT_MAIN, font=ctk.CTkFont(size=12),
                     anchor="w", justify="left", wraplength=340).pack(side="left", fill="x", expand=True)
    ctk.CTkLabel(
        source, text=f"Edit or replace these CSV files — the dashboard reloads within {RELOAD_MS // 1000} seconds.",
        text_color=TEXT_SUB, font=ctk.CTkFont(size=11), anchor="w", justify="left", wraplength=440
    ).pack(fill="x", padx=24, pady=(14, 18))


PAGES = {
    "Overview": overview_page,
    "Performance": performance_page,
    "Audience": audience_page,
    "Engagement": engagement_page,
}


# ---------------------------------------------------------------------------
# MAIN APP
# ---------------------------------------------------------------------------
class AuroraApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Aurora Analytics")
        self.geometry("1180x720")
        self.configure(fg_color=BG)
        self.minsize(1000, 640)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.settings = load_settings()
        self.data = self.error = self.loaded_at = self.stamp = None
        self.page_name = "Overview"

        # Sidebar
        sidebar = Sidebar(self, on_select=self.show_page, width=220)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        # Main content
        main = ctk.CTkFrame(self, fg_color=BG)
        main.grid(row=0, column=1, sticky="nsew", padx=28, pady=24)
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(2, weight=1)

        # Top bar
        top = ctk.CTkFrame(main, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", pady=(0, 22))
        self.welcome_lbl = ctk.CTkLabel(
            top, text="", text_color=TEXT_MAIN,
            font=ctk.CTkFont(size=22, weight="bold")
        )
        self.welcome_lbl.pack(side="left")
        self.clock_lbl = ctk.CTkLabel(
            top, text="", text_color=TEXT_SUB, font=ctk.CTkFont(size=12)
        )
        self.clock_lbl.pack(side="right")

        # Shown only while a data file can't be read
        self.banner = ctk.CTkLabel(
            main, text="", text_color=ACCENT_3, fg_color=CARD_BG, corner_radius=12,
            font=ctk.CTkFont(size=12), anchor="w", justify="left", wraplength=820
        )
        self.content = ctk.CTkFrame(main, fg_color="transparent")
        self.content.grid(row=2, column=0, sticky="nsew")

        self.show_welcome()
        self.tick_clock()
        self.watch_data()

    def show_welcome(self):
        name = self.settings.get("display_name") or ""
        self.welcome_lbl.configure(text=f"Welcome back, {name} 👋" if name else "Welcome back 👋")

    def save_display_name(self, name):
        settings = {**self.settings, "display_name": name}
        (DATA_DIR / SETTINGS_FILE).write_text(
            json.dumps(settings, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        self.settings = settings
        self.show_welcome()

    def watch_data(self):
        stamp = data_stamp()
        if stamp != self.stamp:
            self.stamp = stamp
            try:
                self.data, self.error = load_data(), None
                self.loaded_at = datetime.now()
            except DataError as e:
                self.error = str(e)  # keep showing the last data that loaded
            self.render()
        self.after(RELOAD_MS, self.watch_data)

    def show_page(self, name):
        self.page_name = name
        self.render()

    def render(self):
        if self.error:
            hint = "Showing the last data that loaded. " if self.data else ""
            self.banner.configure(text=f"⚠  Couldn't load data — {self.error}\n"
                                       f"{hint}Fix the file and the dashboard reloads automatically.")
            self.banner.grid(row=1, column=0, sticky="ew", pady=(0, 16), ipadx=16, ipady=10)
        else:
            self.banner.grid_remove()

        for child in self.content.winfo_children():
            child.destroy()
        page = ctk.CTkFrame(self.content, fg_color="transparent")
        page.pack(fill="both", expand=True)
        if self.page_name == "Settings":
            settings_page(page, self)
        elif self.data:
            PAGES[self.page_name](page, self.data)

    def tick_clock(self):
        now = datetime.now().strftime("%A, %d %b  •  %H:%M:%S")
        self.clock_lbl.configure(text=now)
        # wake at the next wall-clock second so drift never skips a second
        self.after(1000 - datetime.now().microsecond // 1000, self.tick_clock)


if __name__ == "__main__":
    app = AuroraApp()
    app.mainloop()

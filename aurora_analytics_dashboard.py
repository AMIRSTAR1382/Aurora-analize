"""
Aurora Analytics — A modern, animated desktop dashboard built with Python.

A portfolio-grade example combining a dark, glassy UI (CustomTkinter) with
live-updating charts (Matplotlib) and smooth micro-interactions — the kind
of visual polish frontend/UI developers bring to Python.

Run:
    pip install customtkinter matplotlib
    python dashboard.py
"""

import random
import math
from datetime import datetime, timedelta

import customtkinter as ctk
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib import font_manager

# ---------------------------------------------------------------------------
# THEME
# ---------------------------------------------------------------------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

BG = "#0b0f19"
CARD_BG = "#121826"
CARD_BG_HOVER = "#161f33"
ACCENT = "#6c5ce7"
ACCENT_2 = "#00d2d3"
ACCENT_3 = "#ff6b6b"
TEXT_MAIN = "#f2f4ff"
TEXT_SUB = "#7d8aa8"
GRID_COLOR = "#1c2438"

plt.rcParams.update({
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
# ANIMATED METRIC CARD
# ---------------------------------------------------------------------------
class MetricCard(ctk.CTkFrame):
    def __init__(self, master, title, value, delta, color, **kwargs):
        super().__init__(master, fg_color=CARD_BG, corner_radius=18, **kwargs)
        self.target_value = value
        self.current_value = 0
        self.color = color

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

        delta_color = "#2ecc71" if delta >= 0 else "#ff6b6b"
        arrow = "▲" if delta >= 0 else "▼"
        self.delta_lbl = ctk.CTkLabel(
            self, text=f"{arrow} {abs(delta)}%  vs last week", text_color=delta_color,
            font=ctk.CTkFont(size=12, weight="bold"), anchor="w"
        )
        self.delta_lbl.grid(row=2, column=0, sticky="w", padx=(24, 16), pady=(4, 18))

        self.bind("<Enter>", lambda e: self.configure(fg_color=CARD_BG_HOVER))
        self.bind("<Leave>", lambda e: self.configure(fg_color=CARD_BG))

        self.animate_value()

    def animate_value(self, step=0, steps=30):
        progress = step / steps
        eased = 1 - (1 - progress) ** 3  # ease-out cubic
        self.current_value = self.target_value * eased
        if isinstance(self.target_value, float):
            self.value_lbl.configure(text=f"{self.current_value:,.1f}")
        else:
            self.value_lbl.configure(text=f"{int(self.current_value):,}")
        if step < steps:
            self.after(16, lambda: self.animate_value(step + 1, steps))


# ---------------------------------------------------------------------------
# SIDEBAR NAV
# ---------------------------------------------------------------------------
class Sidebar(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color=CARD_BG, corner_radius=0, **kwargs)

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


# ---------------------------------------------------------------------------
# LIVE CHART PANEL
# ---------------------------------------------------------------------------
class ChartPanel(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color=CARD_BG, corner_radius=18, **kwargs)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 0))
        ctk.CTkLabel(
            header, text="Revenue Trend", text_color=TEXT_MAIN,
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(side="left")
        ctk.CTkLabel(
            header, text="Last 30 days", text_color=TEXT_SUB,
            font=ctk.CTkFont(size=12)
        ).pack(side="right")

        self.fig, self.ax = plt.subplots(figsize=(6.4, 3.1), dpi=100)
        self.fig.subplots_adjust(left=0.06, right=0.98, top=0.92, bottom=0.15)

        self.data = [random.uniform(30, 70) for _ in range(30)]
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=16, pady=12)

        self.frame_i = 0
        self.draw_chart()
        self.animate_stream()

    def draw_chart(self):
        self.ax.clear()
        x = list(range(len(self.data)))
        self.ax.plot(x, self.data, color=ACCENT_2, linewidth=2.2, zorder=3)
        self.ax.fill_between(x, self.data, min(self.data) - 5,
                              color=ACCENT_2, alpha=0.12, zorder=2)
        self.ax.scatter([x[-1]], [self.data[-1]], color=ACCENT_2, s=40, zorder=4)
        self.ax.grid(True, linewidth=0.4, alpha=0.5)
        for spine in ("top", "right"):
            self.ax.spines[spine].set_visible(False)
        for spine in ("left", "bottom"):
            self.ax.spines[spine].set_color(GRID_COLOR)
        self.ax.set_ylim(min(self.data) - 8, max(self.data) + 8)
        self.canvas.draw()

    def animate_stream(self):
        # simulate a live-updating feed
        last = self.data[-1]
        nxt = max(15, min(85, last + random.uniform(-6, 6)))
        self.data.append(nxt)
        self.data.pop(0)
        self.draw_chart()
        self.after(1400, self.animate_stream)


class DonutPanel(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color=CARD_BG, corner_radius=18, **kwargs)

        ctk.CTkLabel(
            self, text="Traffic Sources", text_color=TEXT_MAIN,
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=24, pady=(20, 0))

        self.fig, self.ax = plt.subplots(figsize=(3.0, 3.1), dpi=100)
        self.fig.subplots_adjust(left=0, right=1, top=1, bottom=0)

        labels = ["Organic", "Social", "Referral", "Direct"]
        sizes = [38, 27, 20, 15]
        colors = [ACCENT, ACCENT_2, ACCENT_3, "#feca57"]

        wedges, _ = self.ax.pie(
            sizes, colors=colors, startangle=90,
            wedgeprops=dict(width=0.38, edgecolor=CARD_BG, linewidth=3)
        )
        self.ax.text(0, 0.05, "100%", ha="center", va="center",
                     color=TEXT_MAIN, fontsize=15, fontweight="bold")
        self.ax.text(0, -0.15, "Total Sessions", ha="center", va="center",
                     color=TEXT_SUB, fontsize=8)

        canvas = FigureCanvasTkAgg(self.fig, master=self)
        canvas.get_tk_widget().pack(padx=12, pady=(4, 4))
        canvas.draw()

        legend = ctk.CTkFrame(self, fg_color="transparent")
        legend.pack(fill="x", padx=24, pady=(0, 18))
        for label, size, color in zip(labels, sizes, colors):
            row = ctk.CTkFrame(legend, fg_color="transparent")
            row.pack(fill="x", pady=2)
            dot = ctk.CTkFrame(row, width=8, height=8, fg_color=color, corner_radius=4)
            dot.pack(side="left", padx=(0, 8))
            ctk.CTkLabel(row, text=label, text_color=TEXT_SUB,
                         font=ctk.CTkFont(size=11)).pack(side="left")
            ctk.CTkLabel(row, text=f"{size}%", text_color=TEXT_MAIN,
                         font=ctk.CTkFont(size=11, weight="bold")).pack(side="right")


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

        # Sidebar
        sidebar = Sidebar(self, width=220)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        # Main content
        main = ctk.CTkFrame(self, fg_color=BG)
        main.grid(row=0, column=1, sticky="nsew", padx=28, pady=24)
        main.grid_columnconfigure((0, 1, 2, 3), weight=1)
        main.grid_rowconfigure(2, weight=1)

        # Top bar
        top = ctk.CTkFrame(main, fg_color="transparent")
        top.grid(row=0, column=0, columnspan=4, sticky="ew", pady=(0, 22))
        ctk.CTkLabel(
            top, text="Welcome back, Amirali 👋", text_color=TEXT_MAIN,
            font=ctk.CTkFont(size=22, weight="bold")
        ).pack(side="left")
        self.clock_lbl = ctk.CTkLabel(
            top, text="", text_color=TEXT_SUB, font=ctk.CTkFont(size=12)
        )
        self.clock_lbl.pack(side="right")
        self.tick_clock()

        # Metric cards
        cards = [
            ("Total Revenue", 48230, 12.4, ACCENT),
            ("Active Users", 8734, 8.1, ACCENT_2),
            ("Conversion Rate", 4.6, -2.3, ACCENT_3),
            ("Avg. Session", 3.2, 5.7, "#feca57"),
        ]
        for i, (title, val, delta, color) in enumerate(cards):
            card = MetricCard(main, title, val, delta, color)
            card.grid(row=1, column=i, sticky="nsew", padx=(0 if i == 0 else 10, 0), pady=(0, 20))

        # Charts row
        chart = ChartPanel(main)
        chart.grid(row=2, column=0, columnspan=3, sticky="nsew", padx=(0, 10))

        donut = DonutPanel(main)
        donut.grid(row=2, column=3, sticky="nsew")

    def tick_clock(self):
        now = datetime.now().strftime("%A, %d %b  •  %H:%M:%S")
        self.clock_lbl.configure(text=now)
        self.after(1000, self.tick_clock)


if __name__ == "__main__":
    app = AuroraApp()
    app.mainloop()

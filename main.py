import csv
import time
import tkinter as tk
from collections import deque
from tkinter import filedialog, ttk

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.patches import RegularPolygon

from simulator_core import CellularSimulation, SimulationParams


class CellularApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Advanced Cellular Network Simulator")
        self.root.geometry("1460x900")
        self.root.configure(bg="#020617")

        # UI typography: Tk doesn't automatically scale fonts when maximizing.
        # Use a bigger default font so the app stays readable on large screens.
        self.ui_font = ("Segoe UI", 12)
        self.ui_font_bold = ("Segoe UI", 12, "bold")
        self.ui_font_title = ("Segoe UI", 18, "bold")
        self.mono_font = ("Consolas", 12)

        self.sim = CellularSimulation()
        self.is_running = False
        self.speed = 1.0
        self.target_dt = 0.1
        self.plot_window = 50.0

        self.start_time = time.perf_counter()
        self.pause_time = None
        self.last_update = self.start_time

        self.t_hist = deque()
        self.rss_hist = deque()
        self.i_hist = deque()
        self.sinr_hist = deque()
        self.handoff_times = deque()
        self.export_rows = []

        self._build_theme()
        self._build_layout()
        self._build_network_tab()
        self._build_metrics_tab()
        self._build_topology_tab()
        self._build_control_tab()
        self._build_concept_tab()
        self._update_status("Ready. Configure topology or click Start.")

        self.root.after(30, self._loop)

    def _build_theme(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#020617")
        style.configure("TLabel", background="#020617", foreground="#e2e8f0", font=self.ui_font)
        style.configure("Title.TLabel", font=self.ui_font_title, foreground="#f8fafc")
        style.configure("TNotebook", background="#020617", borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            background="#1e1b4b",
            foreground="#cbd5e1",
            padding=(15, 9),
            font=self.ui_font_bold,
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", "#312e81"), ("active", "#3730a3")],
            foreground=[("selected", "#ffffff"), ("active", "#f8fafc")],
        )

        # Dark table style (Treeview) for Concept tab
        style.configure(
            "Dark.Treeview",
            background="#0b1220",
            foreground="#e2e8f0",
            fieldbackground="#0b1220",
            rowheight=28,
            bordercolor="#334155",
            borderwidth=0,
            font=self.ui_font,
        )
        style.configure(
            "Dark.Treeview.Heading",
            background="#111827",
            foreground="#f8fafc",
            relief="flat",
            font=self.ui_font_bold,
        )
        style.map(
            "Dark.Treeview",
            background=[("selected", "#1d4ed8")],
            foreground=[("selected", "#ffffff")],
        )
        style.map(
            "Dark.Treeview.Heading",
            background=[("active", "#0f172a")],
        )

    def _build_layout(self):
        header = ttk.Frame(self.root)
        header.pack(fill="x", padx=14, pady=(12, 6))
        ttk.Label(header, text="Advanced Cellular Frequency Reuse App", style="Title.TLabel").pack(side="left")

        self.status_var = tk.StringVar(value="")
        ttk.Label(self.root, textvariable=self.status_var, anchor="w").pack(fill="x", padx=14, pady=(0, 10))

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=14, pady=(0, 12))

        self.tab_network = ttk.Frame(self.notebook)
        self.tab_metrics = ttk.Frame(self.notebook)
        self.tab_topology = ttk.Frame(self.notebook)
        self.tab_controls = ttk.Frame(self.notebook)
        self.tab_concept = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_network, text="Network Dashboard")
        self.notebook.add(self.tab_metrics, text="Signal Analytics")
        self.notebook.add(self.tab_topology, text="Topology Designer")
        self.notebook.add(self.tab_controls, text="Controls & Export")
        self.notebook.add(self.tab_concept, text="Concept")

    def _build_network_tab(self):
        frame = ttk.Frame(self.tab_network)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        top = tk.Frame(frame, bg="#020617")
        top.pack(fill="x", pady=(0, 8))

        self.kpi_serving_var = tk.StringVar(value="Serving: --")
        self.kpi_sinr_var = tk.StringVar(value="SINR: -- dB")
        self.kpi_int_var = tk.StringVar(value="Interference: -- dBm")
        self.kpi_handoff_var = tk.StringVar(value="Handoffs: 0")

        for text_var, bg in [
            (self.kpi_serving_var, "#1e293b"),
            (self.kpi_sinr_var, "#0f766e"),
            (self.kpi_int_var, "#7c2d12"),
            (self.kpi_handoff_var, "#4c1d95"),
        ]:
            card = tk.Label(top, textvariable=text_var, bg=bg, fg="#f8fafc", font=self.ui_font_bold, padx=14, pady=10)
            card.pack(side="left", padx=(0, 8))

        fig, ax = plt.subplots(figsize=(9.5, 6.9), facecolor="#0f172a")
        self.net_fig = fig
        self.net_ax = ax
        self._style_axis(ax, "Network with Tower Areas", "X (km)", "Y (km)")
        self.net_canvas = FigureCanvasTkAgg(fig, master=frame)
        self.net_canvas.get_tk_widget().pack(fill="both", expand=True)
        self._draw_network_static()
        self.net_canvas.draw()

    def _build_metrics_tab(self):
        frame = ttk.Frame(self.tab_metrics)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        fig, ax = plt.subplots(figsize=(9.5, 6.9), facecolor="#0f172a")
        self.met_fig = fig
        self.met_ax = ax
        self._style_axis(ax, "Live Signal Metrics", "Time (s)", "dB / dBm")

        self.rss_line, = ax.plot([], [], color="#f87171", linewidth=2.0, label="Serving RSS")
        self.int_line, = ax.plot([], [], color="#c084fc", linewidth=1.8, linestyle="--", label="Co-channel I")
        self.sinr_line, = ax.plot([], [], color="#22d3ee", linewidth=1.8, label="SINR")
        ax.legend(loc="lower left", fontsize=9, facecolor="#0b1220", edgecolor="#334155", labelcolor="#f8fafc")

        self.met_canvas = FigureCanvasTkAgg(fig, master=frame)
        self.met_canvas.get_tk_widget().pack(fill="both", expand=True)
        self.met_canvas.draw()

    def _build_topology_tab(self):
        frame = ttk.Frame(self.tab_topology)
        frame.pack(fill="both", expand=True, padx=12, pady=12)

        panel = tk.Frame(frame, bg="#111827", highlightthickness=1, highlightbackground="#334155")
        panel.pack(fill="x", pady=(0, 12))

        self.rings_var = tk.IntVar(value=self.sim.params.rings)
        self.reuse_var = tk.IntVar(value=self.sim.params.reuse_groups)
        self.radius_var = tk.DoubleVar(value=self.sim.params.cell_radius_km)
        self.path_loss_var = tk.DoubleVar(value=self.sim.params.path_loss_exp)

        row = 0
        self._add_labeled_spin(panel, "Hex Rings:", self.rings_var, 1, 4, row, step=1)
        self._add_labeled_spin(panel, "Reuse Groups:", self.reuse_var, 2, 7, row, step=1, col=2)
        row += 1
        self._add_labeled_spin(panel, "Cell Radius (km):", self.radius_var, 0.4, 1.5, row, step=0.1)
        self._add_labeled_spin(panel, "Path Loss Exp:", self.path_loss_var, 2.0, 4.0, row, step=0.1, col=2)

        apply_btn = tk.Button(panel, text="Apply Topology", command=self.apply_topology, bg="#2563eb", fg="white", relief="flat", width=16, font=self.ui_font_bold)
        apply_btn.grid(row=2, column=0, padx=14, pady=14, sticky="w")

        self.topology_info = tk.Label(panel, text="", bg="#111827", fg="#e2e8f0", font=self.mono_font, justify="left")
        self.topology_info.grid(row=2, column=2, columnspan=2, sticky="w", padx=8, pady=8)
        self._refresh_topology_info()

        self.preview = tk.Text(
            frame,
            bg="#0b1220",
            fg="#dbeafe",
            font=self.mono_font,
            wrap="word",
            relief="flat",
            padx=14,
            pady=12,
            height=12,
        )
        self.preview.pack(fill="both", expand=True)
        self.preview.insert("1.0", self._topology_preview_text())
        self.preview.configure(state="disabled")

    def _build_control_tab(self):
        frame = ttk.Frame(self.tab_controls)
        frame.pack(fill="both", expand=True, padx=12, pady=12)

        box = tk.Frame(frame, bg="#111827", highlightthickness=1, highlightbackground="#334155")
        box.pack(fill="x", pady=(0, 12))

        tk.Label(box, text="Run Control", bg="#111827", fg="#f8fafc", font=self.ui_font_title).grid(row=0, column=0, columnspan=5, sticky="w", padx=14, pady=(12, 8))
        tk.Button(box, text="Start", command=self.start, bg="#16a34a", fg="white", relief="flat", width=11, font=self.ui_font_bold).grid(row=1, column=0, padx=14, pady=10)
        tk.Button(box, text="Pause", command=self.pause, bg="#d97706", fg="white", relief="flat", width=11, font=self.ui_font_bold).grid(row=1, column=1, padx=8, pady=10)
        tk.Button(box, text="Reset", command=self.reset, bg="#2563eb", fg="white", relief="flat", width=11, font=self.ui_font_bold).grid(row=1, column=2, padx=8, pady=10)
        tk.Button(box, text="Export CSV", command=self.export_csv, bg="#0891b2", fg="white", relief="flat", width=11, font=self.ui_font_bold).grid(row=1, column=3, padx=8, pady=10)
        tk.Button(box, text="Exit", command=self.stop, bg="#dc2626", fg="white", relief="flat", width=11, font=self.ui_font_bold).grid(row=1, column=4, padx=8, pady=10)

        tk.Label(box, text="User Speed:", bg="#111827", fg="#cbd5e1", font=self.ui_font).grid(row=2, column=0, sticky="w", padx=14, pady=(0, 8))
        self.speed_var = tk.DoubleVar(value=1.0)
        tk.Scale(
            box,
            from_=0.3,
            to=3.0,
            resolution=0.1,
            orient="horizontal",
            variable=self.speed_var,
            command=self._on_speed_change,
            length=330,
            bg="#111827",
            fg="#e2e8f0",
            troughcolor="#334155",
            highlightthickness=0,
        ).grid(row=2, column=1, columnspan=3, sticky="w")

        tk.Label(box, text="Step (s):", bg="#111827", fg="#cbd5e1", font=self.ui_font).grid(row=3, column=0, sticky="w", padx=14, pady=(6, 12))
        self.step_var = tk.DoubleVar(value=self.target_dt)
        tk.Scale(
            box,
            from_=0.05,
            to=0.50,
            resolution=0.01,
            orient="horizontal",
            variable=self.step_var,
            command=self._on_step_change,
            length=330,
            bg="#111827",
            fg="#e2e8f0",
            troughcolor="#334155",
            highlightthickness=0,
        ).grid(row=3, column=1, columnspan=3, sticky="w", pady=(6, 12))

        self.live_info = tk.Label(frame, text="Live info will appear while running.", justify="left", anchor="nw", bg="#020617", fg="#e2e8f0", font=self.mono_font)
        self.live_info.pack(fill="both", expand=True)

    def _build_concept_tab(self):
        frame = ttk.Frame(self.tab_concept)
        frame.pack(fill="both", expand=True, padx=12, pady=12)

        header = tk.Frame(frame, bg="#020617")
        header.pack(fill="x", pady=(0, 10))
        tk.Label(
            header,
            text="Concept Guide for the Cellular Frequency Reuse App",
            bg="#020617",
            fg="#f8fafc",
            font=self.ui_font_title,
        ).pack(side="left")

        # Two-column layout: left explanation, right tables
        body = tk.PanedWindow(frame, orient="horizontal", sashwidth=6, bg="#020617", relief="flat")
        body.pack(fill="both", expand=True)

        left = tk.Frame(body, bg="#0b1220", highlightthickness=1, highlightbackground="#334155")
        right = tk.Frame(body, bg="#0b1220", highlightthickness=1, highlightbackground="#334155")
        body.add(left, stretch="always", minsize=420)
        body.add(right, stretch="always", minsize=520)

        # Left: concise narrative (editable in code; read-only in UI)
        narrative = tk.Text(
            left,
            bg="#0b1220",
            fg="#e2e8f0",
            insertbackground="#e2e8f0",
            font=self.mono_font,
            relief="flat",
            wrap="word",
            padx=14,
            pady=12,
        )
        narrative.pack(fill="both", expand=True)
        narrative.insert(
            "1.0",
            "What this simulator demonstrates\n"
            "--------------------------------\n"
            "• A hexagonal cellular layout with multiple base stations.\n"
            "• Frequency reuse: cells are assigned frequency groups (F1..FN).\n"
            "• A moving mobile user (UE) that changes serving cell (handoff).\n"
            "• Received Signal Strength (RSS) using a path-loss model.\n"
            "• Co-channel interference from towers using the SAME frequency group.\n"
            "• SINR trend over time (quality vs interference).\n\n"
        )
        narrative.configure(state="disabled")

        # Right: tables stacked vertically
        right_top = tk.Frame(right, bg="#0b1220")
        right_top.pack(fill="both", expand=True, padx=10, pady=(10, 6))
        right_bottom = tk.Frame(right, bg="#0b1220")
        right_bottom.pack(fill="both", expand=True, padx=10, pady=(6, 10))

        # Table 1: symbols + formulas
        tk.Label(right_top, text="Key Symbols & Formulas", bg="#0b1220", fg="#f8fafc", font=self.ui_font_bold).pack(anchor="w", pady=(0, 6))
        sym_cols = ("Symbol", "Meaning", "Formula / Notes")
        sym = ttk.Treeview(right_top, columns=sym_cols, show="headings", style="Dark.Treeview", height=7)
        for c, w in zip(sym_cols, (110, 230, 360)):
            sym.heading(c, text=c)
            sym.column(c, width=w, anchor="w")
        sym.pack(fill="both", expand=True)
        sym.insert("", "end", values=("RSS", "Received Signal Strength", "RSS(dBm)=Pt(dBm)−PL(d)"))
        sym.insert("", "end", values=("PL(d)", "Path Loss", "PL0 + 10·n·log10(d)"))
        sym.insert("", "end", values=("n", "Path-loss exponent", "Higher n ⇒ faster power decay"))
        sym.insert("", "end", values=("S", "Serving signal power", "Linear domain (mW) for SINR"))
        sym.insert("", "end", values=("I", "Co-channel interference", "Sum of co-channel powers (mW)"))
        sym.insert("", "end", values=("N", "Noise floor", "Configured noise power (mW)"))
        sym.insert("", "end", values=("SINR", "Signal-to-Interference+Noise", "SINR(dB)=10·log10(S/(I+N))"))

        # Table 2: concept table (reuse, handoff, KPIs)
        tk.Label(right_bottom, text="Concepts → What to Observe in the App", bg="#0b1220", fg="#f8fafc", font=self.ui_font_bold).pack(anchor="w", pady=(0, 6))
        obs_cols = ("Concept", "Where to look", "What it means")
        obs = ttk.Treeview(right_bottom, columns=obs_cols, show="headings", style="Dark.Treeview", height=7)
        for c, w in zip(obs_cols, (180, 190, 330)):
            obs.heading(c, text=c)
            obs.column(c, width=w, anchor="w")
        obs.pack(fill="both", expand=True)
        obs.insert("", "end", values=("Frequency reuse", "Network Dashboard", "Different colors = different frequency groups"))
        obs.insert("", "end", values=("Co-channel cells", "Network Dashboard", "Same color towers are potential interferers"))
        obs.insert("", "end", values=("Cell selection", "KPI: Serving", "UE connects to tower with maximum RSS"))
        obs.insert("", "end", values=("Handoff", "KPI + Analytics", "Serving tower changes as UE moves"))
        obs.insert("", "end", values=("Interference", "Signal Analytics", "I rises when co-channel towers are nearer"))
        obs.insert("", "end", values=("SINR quality", "Signal Analytics", "Higher SINR ⇒ better link reliability"))
        obs.insert("", "end", values=("Spectrum efficiency", "Topology Designer", "Lower reuse groups ⇒ more reuse but more interference risk"))

    def _style_axis(self, ax, title: str, xlabel: str, ylabel: str):
        ax.set_facecolor("#0b1220")
        for spine in ax.spines.values():
            spine.set_color("#334155")
        ax.tick_params(colors="#cbd5e1")
        ax.grid(True, linestyle="--", alpha=0.25, color="#64748b")
        ax.set_title(title, color="#f8fafc")
        ax.set_xlabel(xlabel, color="#cbd5e1")
        ax.set_ylabel(ylabel, color="#cbd5e1")

    def _add_labeled_spin(self, parent, label, var, min_val, max_val, row, step=1, col=0):
        tk.Label(parent, text=label, bg="#111827", fg="#cbd5e1", font=self.ui_font).grid(row=row, column=col, sticky="w", padx=14, pady=10)
        spin = tk.Spinbox(parent, from_=min_val, to=max_val, increment=step, textvariable=var, width=10, bg="#1f2937", fg="#f8fafc", relief="flat", font=self.ui_font)
        spin.grid(row=row, column=col + 1, sticky="w", padx=8, pady=8)

    def _draw_network_static(self):
        ax = self.net_ax
        ax.clear()
        self._style_axis(ax, "Network with Tower Areas", "X (km)", "Y (km)")

        xs = [x for x, _ in self.sim.bs_positions]
        ys = [y for _, y in self.sim.bs_positions]
        ax.set_xlim(min(xs) - 2.0, max(xs) + 2.0)
        ax.set_ylim(min(ys) - 2.0, max(ys) + 2.0)
        ax.set_aspect("equal", adjustable="box")

        for i, (q, r, x, y) in enumerate(self.sim.cells):
            group = self.sim.bs_groups[i]
            color = self.sim.freq_colors[group]
            coverage = plt.Circle((x, y), self.sim.params.cell_radius_km, edgecolor=color, facecolor="none", linestyle="--", alpha=0.5, linewidth=1.1)
            ax.add_patch(coverage)
            patch = RegularPolygon((x, y), numVertices=6, radius=self.sim.params.cell_radius_km, orientation=0.52, facecolor=color, edgecolor="#111827", alpha=0.18, linewidth=1.0)
            ax.add_patch(patch)
            ax.plot(x, y, "^", color=color, markersize=7, markeredgecolor="#0b1220")
            ax.text(x, y + 0.14, f"BS{i+1}\n{group}", color="#e2e8f0", fontsize=7, ha="center")

        for g in self.sim.frequency_groups:
            ax.plot([], [], color=self.sim.freq_colors[g], linewidth=7, alpha=0.65, label=g)
        self.user_dot, = ax.plot([], [], "o", color="#f43f5e", markersize=8, label="User")
        self.serving_line, = ax.plot([], [], "--", color="#f43f5e", linewidth=1.8, label="Serving Link")
        self.serving_text = ax.text(0.02, 0.98, "", transform=ax.transAxes, color="#f8fafc", va="top", fontsize=10)
        ax.legend(loc="lower right", fontsize=8, facecolor="#0b1220", edgecolor="#334155", labelcolor="#f8fafc")

    def _topology_preview_text(self):
        cells = len(self.sim.cells)
        return (
            "Topology Summary\n"
            "----------------\n"
            f"Cells / Towers: {cells}\n"
            f"Rings: {self.sim.params.rings}\n"
            f"Reuse Groups: {self.sim.params.reuse_groups}\n"
            f"Cell Radius: {self.sim.params.cell_radius_km:.2f} km\n"
            f"Path Loss Exponent: {self.sim.params.path_loss_exp:.2f}\n\n"
            "Tip: Increase rings + reuse groups to show larger network planning."
        )

    def _refresh_topology_info(self):
        cells = len(self.sim.cells)
        self.topology_info.configure(
            text=(
                f"Towers: {cells}\n"
                f"Frequency Sets: {self.sim.params.reuse_groups}\n"
                f"Radius: {self.sim.params.cell_radius_km:.2f} km"
            )
        )

    def apply_topology(self):
        self.pause()
        params = SimulationParams(
            cell_radius_km=float(self.radius_var.get()),
            rings=int(self.rings_var.get()),
            tx_power_dbm=self.sim.params.tx_power_dbm,
            noise_floor_dbm=self.sim.params.noise_floor_dbm,
            pl0_db=self.sim.params.pl0_db,
            path_loss_exp=float(self.path_loss_var.get()),
            min_distance_km=self.sim.params.min_distance_km,
            reuse_groups=int(self.reuse_var.get()),
        )
        self.sim = CellularSimulation(params)
        self.reset(clear_topology=False)
        self._draw_network_static()
        self.net_canvas.draw_idle()
        self._refresh_topology_info()
        self.preview.configure(state="normal")
        self.preview.delete("1.0", "end")
        self.preview.insert("1.0", self._topology_preview_text())
        self.preview.configure(state="disabled")
        self._update_status("Topology updated and network rebuilt.")

    def _on_speed_change(self, _):
        self.speed = float(self.speed_var.get())
        self._update_status(f"Speed set to {self.speed:.1f}x")

    def _on_step_change(self, _):
        self.target_dt = float(self.step_var.get())
        self._update_status(f"Simulation step set to {self.target_dt:.2f}s")

    def _update_status(self, text):
        self.status_var.set(text)

    def start(self):
        if not self.is_running:
            self.is_running = True
            if self.pause_time is not None:
                paused = time.perf_counter() - self.pause_time
                self.start_time += paused
                self.last_update += paused
                self.pause_time = None
            self._update_status("Simulation running...")

    def pause(self):
        if self.is_running:
            self.is_running = False
            self.pause_time = time.perf_counter()
            self._update_status("Simulation paused.")

    def reset(self, clear_topology=True):
        self.sim.reset()
        self.t_hist.clear()
        self.rss_hist.clear()
        self.i_hist.clear()
        self.sinr_hist.clear()
        self.handoff_times.clear()
        self.export_rows.clear()

        self.start_time = time.perf_counter()
        self.last_update = self.start_time
        self.pause_time = None
        self.is_running = False

        self.user_dot.set_data([], [])
        self.serving_line.set_data([], [])
        self.serving_text.set_text("")
        self.rss_line.set_data([], [])
        self.int_line.set_data([], [])
        self.sinr_line.set_data([], [])
        self.kpi_serving_var.set("Serving: --")
        self.kpi_sinr_var.set("SINR: -- dB")
        self.kpi_int_var.set("Interference: -- dBm")
        self.kpi_handoff_var.set("Handoffs: 0")
        self.live_info.configure(text="Live info reset.")

        self.net_canvas.draw_idle()
        self.met_canvas.draw_idle()
        if clear_topology:
            self._update_status("Simulation reset.")

    def export_csv(self):
        if not self.export_rows:
            self._update_status("No data to export. Run simulation first.")
            return
        path = filedialog.asksaveasfilename(
            title="Export Simulation Data",
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
        )
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(self.export_rows[0].keys()))
            writer.writeheader()
            writer.writerows(self.export_rows)
        self._update_status(f"Exported CSV: {path}")

    def stop(self):
        self.root.destroy()

    def _loop(self):
        now = time.perf_counter()
        if self.is_running and (now - self.last_update) >= self.target_dt:
            self.last_update += self.target_dt
            sim_t = now - self.start_time
            result = self.sim.step(sim_t, speed=self.speed)
            self._render_step(result)
        self.root.after(30, self._loop)

    def _render_step(self, result: dict):
        t = result["time_s"]
        ux = result["user_x"]
        uy = result["user_y"]
        bx = result["serving_bx"]
        by = result["serving_by"]

        self.user_dot.set_data([ux], [uy])
        self.serving_line.set_data([ux, bx], [uy, by])
        self.serving_text.set_text(
            f"Serving BS: BS{result['serving_idx'] + 1} ({result['serving_group']})\n"
            f"RSS: {result['serving_rss_dbm']:.2f} dBm | SINR: {result['sinr_db']:.2f} dB"
        )

        self.kpi_serving_var.set(f"Serving: BS{result['serving_idx'] + 1} ({result['serving_group']})")
        self.kpi_sinr_var.set(f"SINR: {result['sinr_db']:.2f} dB")
        self.kpi_int_var.set(f"Interference: {result['interference_dbm']:.2f} dBm")
        self.kpi_handoff_var.set(f"Handoffs: {result['handoffs']}")

        self.t_hist.append(t)
        self.rss_hist.append(result["serving_rss_dbm"])
        self.i_hist.append(result["interference_dbm"])
        self.sinr_hist.append(result["sinr_db"])
        if result["handoff_event"]:
            self.handoff_times.append(t)

        while self.t_hist and (t - self.t_hist[0] > self.plot_window):
            self.t_hist.popleft()
            self.rss_hist.popleft()
            self.i_hist.popleft()
            self.sinr_hist.popleft()
        while self.handoff_times and (t - self.handoff_times[0] > self.plot_window):
            self.handoff_times.popleft()

        t_vals = list(self.t_hist)
        rss_vals = list(self.rss_hist)
        int_vals = list(self.i_hist)
        sinr_vals = list(self.sinr_hist)
        self.rss_line.set_data(t_vals, rss_vals)
        self.int_line.set_data(t_vals, int_vals)
        self.sinr_line.set_data(t_vals, sinr_vals)

        if t_vals:
            self.met_ax.set_xlim(max(0.0, t - self.plot_window), t + 0.5)
            y_all = rss_vals + int_vals + sinr_vals
            self.met_ax.set_ylim(min(y_all) - 4.0, max(y_all) + 4.0)

        lines = self.met_ax.lines
        while len(lines) > 3:
            lines[-1].remove()
            lines = self.met_ax.lines
        for ht in self.handoff_times:
            self.met_ax.axvline(ht, color="#94a3b8", linestyle=":", linewidth=1.0, alpha=0.7)

        self.live_info.configure(
            text=(
                f"Time: {t:6.1f} s\n"
                f"Serving: BS{result['serving_idx'] + 1} ({result['serving_group']})\n"
                f"RSS: {result['serving_rss_dbm']:7.2f} dBm\n"
                f"Interference: {result['interference_dbm']:7.2f} dBm\n"
                f"SINR: {result['sinr_db']:7.2f} dB\n"
                f"Interferers: {result['interferers']}\n"
                f"Handoffs: {result['handoffs']}\n"
                f"Reuse Groups: {self.sim.params.reuse_groups}"
            )
        )

        self.export_rows.append(
            {
                "time_s": round(t, 3),
                "serving_idx": result["serving_idx"] + 1,
                "serving_group": result["serving_group"],
                "serving_rss_dbm": round(result["serving_rss_dbm"], 3),
                "interference_dbm": round(result["interference_dbm"], 3),
                "sinr_db": round(result["sinr_db"], 3),
                "interferers": result["interferers"],
                "handoffs": result["handoffs"],
                "reuse_groups": self.sim.params.reuse_groups,
                "rings": self.sim.params.rings,
            }
        )

        self.net_canvas.draw_idle()
        self.met_canvas.draw_idle()


def main():
    root = tk.Tk()
    app = CellularApp(root)
    _ = app
    root.mainloop()


if __name__ == "__main__":
    main()

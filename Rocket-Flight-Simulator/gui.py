"""
gui.py
──────
PyQt5 main window.  All simulation and drawing logic is delegated to
physics.py and rocket_drawing.py so this file stays focused on UI concerns.
"""

import math
import os

import numpy as np
import matplotlib
matplotlib.use("Qt5Agg")
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from mpl_toolkits.mplot3d import Axes3D          # noqa: F401 – registers projection

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QDoubleSpinBox, QCheckBox, QComboBox,
    QGroupBox, QFrame, QSizePolicy, QFileDialog, QMessageBox,
    QProgressBar, QApplication,
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal

from config   import DEFAULTS, BG, BG2, CARD, BORDER, ORANGE, BLUE, GREEN, PURPLE, WHITE, MUTED
from physics  import simulate
from rocket_drawing import draw_rocket_2d, add_rocket_3d, draw_scene_2d, draw_scene_3d


# ─────────────────────────────────────────────────────────────────────────────
#  BACKGROUND SIMULATION THREAD
# ─────────────────────────────────────────────────────────────────────────────

class SimWorker(QThread):
    finished = pyqtSignal(dict, dict)
    error    = pyqtSignal(str)

    def __init__(self, params, h):
        super().__init__()
        self.params = params
        self.h      = h

    def run(self):
        try:
            euler_res = simulate(self.params, self.h, "euler")
            rk4_res   = simulate(self.params, self.h, "rk4")
            self.finished.emit(euler_res, rk4_res)
        except Exception as exc:
            self.error.emit(str(exc))


# ─────────────────────────────────────────────────────────────────────────────
#  HELPERS — reusable widget primitives
# ─────────────────────────────────────────────────────────────────────────────

class ParamRow(QWidget):
    """A single labelled spin-box row used in the parameter panel."""

    def __init__(self, label, default, min_val, max_val,
                 decimals=2, suffix="", parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 2, 0, 2)

        lbl = QLabel(label)
        lbl.setFixedWidth(210)
        lbl.setStyleSheet(f"color:{MUTED}; font-size:12px;")
        layout.addWidget(lbl)

        self.spin = QDoubleSpinBox()
        self.spin.setRange(min_val, max_val)
        self.spin.setDecimals(decimals)
        self.spin.setValue(default)
        if suffix:
            self.spin.setSuffix(f"  {suffix}")
        self.spin.setFixedWidth(130)
        self.spin.setStyleSheet(f"""
            QDoubleSpinBox {{
                background:{CARD}; color:{WHITE};
                border:1px solid {BORDER}; border-radius:4px;
                padding:4px 8px; font-size:12px;
            }}
            QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {{
                background:{BORDER}; width:16px;
            }}
        """)
        layout.addWidget(self.spin)

    def value(self):
        return self.spin.value()

    def set_value(self, v):
        self.spin.setValue(v)


def _make_button(text, bg, fg="#0A0E1A"):
    btn = QPushButton(text)
    btn.setFixedHeight(38)
    btn.setCursor(Qt.PointingHandCursor)
    btn.setStyleSheet(f"""
        QPushButton {{
            background:{bg}; color:{fg};
            border:none; border-radius:6px;
            font-size:13px; font-weight:bold; letter-spacing:1px;
        }}
        QPushButton:hover {{ background:{bg}cc; }}
        QPushButton:disabled {{ background:#334155; color:{MUTED}; }}
    """)
    return btn


def _make_checkbox(text, color=WHITE, checked=False):
    cb = QCheckBox(text)
    cb.setChecked(checked)
    cb.setStyleSheet(f"color:{color}; font-size:12px;")
    return cb


def _hline():
    line = QFrame()
    line.setFrameShape(QFrame.HLine)
    line.setStyleSheet(f"color:{BORDER};")
    return line


def _section(title):
    box = QGroupBox(title)
    box.setStyleSheet(f"""
        QGroupBox {{
            color:{WHITE}; font-size:12px; font-weight:bold;
            border:1px solid {BORDER}; border-radius:6px;
            margin-top:8px; padding-top:6px;
        }}
        QGroupBox::title {{
            subcontrol-origin:margin; left:10px;
            padding:0 4px; color:{ORANGE};
        }}
    """)
    vbox = QVBoxLayout()
    vbox.setContentsMargins(8, 10, 8, 8)
    vbox.setSpacing(4)
    box.setLayout(vbox)
    return box


# ─────────────────────────────────────────────────────────────────────────────
#  MATPLOTLIB CANVAS WRAPPER
# ─────────────────────────────────────────────────────────────────────────────

class MplCanvas(FigureCanvas):
    def __init__(self, parent=None, width=8, height=5, dpi=100, proj3d=False):
        self.fig = Figure(figsize=(width, height), dpi=dpi, facecolor=BG)
        if proj3d:
            self.ax = self.fig.add_subplot(111, projection="3d")
        else:
            self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor(BG2)
        super().__init__(self.fig)
        self.setParent(parent)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)


# ─────────────────────────────────────────────────────────────────────────────
#  MAIN WINDOW
# ─────────────────────────────────────────────────────────────────────────────

class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("🚀  Rocket Flight Simulator")
        self.resize(1420, 880)
        self.setStyleSheet(f"background:{BG}; color:{WHITE};")

        self.euler_res   = None
        self.rk4_res     = None
        self._anim_obj   = None
        self._anim_mode  = None
        self._last_params = None

        self._build_ui()

    # ── TOP-LEVEL LAYOUT ──────────────────────────────────────────────────────

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_left_panel())
        root.addWidget(self._build_right_panel(), stretch=1)

    # ── LEFT PANEL ────────────────────────────────────────────────────────────

    def _build_left_panel(self):
        left = QWidget()
        left.setFixedWidth(410)
        left.setStyleSheet(f"background:{BG2}; border-right:1px solid {BORDER};")
        lv = QVBoxLayout(left)
        lv.setContentsMargins(18, 18, 18, 18)
        lv.setSpacing(10)

        # ── Header ───────────────────────────────────────────────────────────
        title = QLabel("ROCKET FLIGHT\nSIMULATOR")
        title.setStyleSheet(f"""
            font-family:'Courier New', monospace;
            font-size:20px; font-weight:bold;
            color:{ORANGE}; letter-spacing:3px;
        """)
        lv.addWidget(title)

        sub = QLabel("ECEN 4293  ·  Numerical Methods")
        sub.setStyleSheet(f"color:{MUTED}; font-size:10px; letter-spacing:1px;")
        lv.addWidget(sub)
        lv.addWidget(_hline())

        # ── Rocket parameters ─────────────────────────────────────────────────
        rg = _section("⚙  Rocket Parameters")
        self.p_m_total   = self._add_param(rg, "Total Mass",          DEFAULTS["m_total"],   0.5,  10000, suffix="kg")
        self.p_m_fuel    = self._add_param(rg, "Fuel Mass",           DEFAULTS["m_fuel"],    0.1,   9999, suffix="kg")
        self.p_thrust    = self._add_param(rg, "Thrust Force",        DEFAULTS["thrust"],    1.0, 500000, suffix="N")
        self.p_burn_time = self._add_param(rg, "Burn Time",           DEFAULTS["burn_time"], 0.1,    600, suffix="s")
        self.p_Cd        = self._add_param(rg, "Drag Coefficient",    DEFAULTS["Cd"],        0.0,     10, decimals=3)
        self.p_A         = self._add_param(rg, "Cross-Section Area",  DEFAULTS["A"],         0.001,  100, decimals=4, suffix="m²")
        self.p_angle_el  = self._add_param(rg, "Elevation Angle",     DEFAULTS["angle_el"],  1.0,     89, suffix="°")
        self.p_angle_az  = self._add_param(rg, "Azimuth Angle (3D)",  DEFAULTS["angle_az"],  0.0,    360, suffix="°")
        self.p_v0        = self._add_param(rg, "Initial Velocity",    DEFAULTS["v0"],        0.0,   1000, suffix="m/s")
        lv.addWidget(rg)

        # ── Simulation options ────────────────────────────────────────────────
        og = _section("🔧  Simulation Options")
        self.p_h = self._add_param(og, "Time Step Size", DEFAULTS["h"], 0.001, 1.0, decimals=4, suffix="s")

        # Toggles row
        row1 = QWidget(); r1 = QHBoxLayout(row1); r1.setContentsMargins(0,0,0,0)
        self.chk_drag = _make_checkbox("Air Drag",  WHITE,  checked=True)
        self.chk_3d   = _make_checkbox("3D Mode",   BLUE,   checked=False)
        self.chk_step = _make_checkbox("Step-Size Study", MUTED, checked=False)
        r1.addWidget(self.chk_drag)
        r1.addWidget(self.chk_3d)
        r1.addWidget(self.chk_step)
        og.layout().addWidget(row1)

        # Save options row
        row2 = QWidget(); r2 = QHBoxLayout(row2); r2.setContentsMargins(0,4,0,0); r2.setSpacing(10)
        self.chk_save_traj = _make_checkbox("Save trajectory PNG", MUTED, checked=False)
        self.chk_save_anim = _make_checkbox("Save animation",      MUTED, checked=False)
        r2.addWidget(self.chk_save_traj)
        r2.addWidget(self.chk_save_anim)
        og.layout().addWidget(row2)

        # Animation format
        row3 = QWidget(); r3 = QHBoxLayout(row3); r3.setContentsMargins(0,2,0,0); r3.setSpacing(8)
        fmt_lbl = QLabel("Animation format:")
        fmt_lbl.setStyleSheet(f"color:{MUTED}; font-size:12px;")
        self.fmt_combo = QComboBox()
        self.fmt_combo.addItems(["GIF", "MP4"])
        self.fmt_combo.setStyleSheet(f"""
            QComboBox {{
                background:{CARD}; color:{WHITE};
                border:1px solid {BORDER}; border-radius:4px;
                padding:3px 8px; font-size:12px;
            }}
            QComboBox QAbstractItemView {{
                background:{CARD}; color:{WHITE};
                selection-background-color:{BORDER};
            }}
        """)
        r3.addWidget(fmt_lbl); r3.addWidget(self.fmt_combo); r3.addStretch()
        og.layout().addWidget(row3)
        lv.addWidget(og)

        lv.addWidget(_hline())

        # ── Action buttons ────────────────────────────────────────────────────
        btn_defaults = _make_button("⚡  Run with Defaults", ORANGE)
        btn_defaults.clicked.connect(self._run_defaults)
        lv.addWidget(btn_defaults)

        btn_run = _make_button("▶  Run Simulation", GREEN)
        btn_run.clicked.connect(self._run_sim)
        lv.addWidget(btn_run)

        self.btn_anim = _make_button("🎬  Animate", BLUE)
        self.btn_anim.clicked.connect(self._run_animation)
        lv.addWidget(self.btn_anim)

        # Progress bar
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setVisible(False)
        self.progress.setStyleSheet(f"""
            QProgressBar {{
                background:{CARD}; border:1px solid {BORDER};
                border-radius:4px; height:6px;
            }}
            QProgressBar::chunk {{ background:{ORANGE}; border-radius:4px; }}
        """)
        lv.addWidget(self.progress)

        self.status_lbl = QLabel("Ready.")
        self.status_lbl.setStyleSheet(f"color:{MUTED}; font-size:11px;")
        lv.addWidget(self.status_lbl)
        lv.addStretch()

        return left

    def _add_param(self, group, label, default, min_v, max_v,
                   decimals=2, suffix=""):
        row = ParamRow(label, default, min_v, max_v, decimals, suffix)
        group.layout().addWidget(row)
        return row

    # ── RIGHT PANEL ───────────────────────────────────────────────────────────

    def _build_right_panel(self):
        right = QWidget()
        rv    = QVBoxLayout(right)
        rv.setContentsMargins(12, 12, 12, 12)
        rv.setSpacing(8)

        # Tab buttons
        tab_row = QWidget()
        tr = QHBoxLayout(tab_row); tr.setContentsMargins(0,0,0,0); tr.setSpacing(6)
        self.tab_btns = {}
        for name in ["Trajectory", "Step-Size Study", "Animation"]:
            tb = QPushButton(name)
            tb.setCheckable(True)
            tb.setStyleSheet(self._tab_style())
            tb.clicked.connect(lambda _, n=name: self._switch_tab(n))
            tr.addWidget(tb)
            self.tab_btns[name] = tb
        tr.addStretch()
        rv.addWidget(tab_row)

        # Plot canvases (shown/hidden by tab selection)
        self.canvas_traj  = MplCanvas(width=9, height=5)
        self.canvas_step  = MplCanvas(width=9, height=5)
        self.canvas_anim  = MplCanvas(width=9, height=5)

        for c in [self.canvas_traj, self.canvas_step, self.canvas_anim]:
            rv.addWidget(c, stretch=1)

        self.canvas_step.setVisible(False)
        self.canvas_anim.setVisible(False)

        # Results bar
        rv.addWidget(self._build_results_bar())

        self._switch_tab("Trajectory")
        self._draw_placeholder()
        return right

    def _build_results_bar(self):
        w = QWidget()
        w.setFixedHeight(68)
        w.setStyleSheet(f"background:{CARD}; border-radius:6px;")
        hl = QHBoxLayout(w)
        hl.setContentsMargins(16, 8, 16, 8)
        hl.setSpacing(0)

        self.result_labels = {}
        metrics = [
            ("Max Altitude",   "max_alt",       "m"),
            ("Total Range",    "total_range",   "m"),
            ("Flight Time",    "flight_time",   "s"),
            ("Burnout Speed",  "burnout_speed", "m/s"),
            ("Impact Speed",   "impact_speed",  "m/s"),
        ]
        for i, (label, key, unit) in enumerate(metrics):
            col = QWidget(); cv = QVBoxLayout(col); cv.setContentsMargins(0,0,0,0); cv.setSpacing(2)
            val_lbl = QLabel("—")
            val_lbl.setAlignment(Qt.AlignCenter)
            val_lbl.setStyleSheet(f"color:{ORANGE}; font-size:16px; font-weight:bold;")
            sub_lbl = QLabel(f"{label} ({unit})")
            sub_lbl.setAlignment(Qt.AlignCenter)
            sub_lbl.setStyleSheet(f"color:{MUTED}; font-size:10px;")
            cv.addWidget(val_lbl); cv.addWidget(sub_lbl)
            hl.addWidget(col, stretch=1)
            if i < len(metrics) - 1:
                div = QFrame(); div.setFrameShape(QFrame.VLine)
                div.setStyleSheet(f"color:{BORDER};")
                hl.addWidget(div)
            self.result_labels[key] = val_lbl
        return w

    # ── TAB SWITCHING ─────────────────────────────────────────────────────────

    def _switch_tab(self, name):
        for n, b in self.tab_btns.items():
            b.setChecked(n == name)
        self.canvas_traj.setVisible(name == "Trajectory")
        self.canvas_step.setVisible(name == "Step-Size Study")
        self.canvas_anim.setVisible(name == "Animation")

    def _tab_style(self):
        return f"""
            QPushButton {{
                background:{CARD}; color:{MUTED};
                border:1px solid {BORDER}; border-radius:4px;
                padding:5px 14px; font-size:12px;
            }}
            QPushButton:checked {{
                background:{BORDER}; color:{WHITE}; font-weight:bold;
            }}
        """

    # ── PLACEHOLDER ───────────────────────────────────────────────────────────

    def _draw_placeholder(self):
        ax = self.canvas_traj.ax
        ax.set_facecolor(BG2)
        ax.text(0.5, 0.5, "🚀  Configure parameters and click Run",
                ha="center", va="center", transform=ax.transAxes,
                color=MUTED, fontsize=14)
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_edgecolor(BORDER)
        self.canvas_traj.draw()

    # ── COLLECT PARAMS ────────────────────────────────────────────────────────

    def _collect_params(self):
        mt = self.p_m_total.value()
        mf = self.p_m_fuel.value()
        if mf >= mt:
            QMessageBox.warning(self, "Invalid Input",
                                "Fuel mass must be less than total mass.")
            return None
        return {
            "m_total":   mt,
            "m_fuel":    mf,
            "m_dry":     mt - mf,
            "thrust":    self.p_thrust.value(),
            "burn_time": self.p_burn_time.value(),
            "Cd":        self.p_Cd.value(),
            "A":         self.p_A.value(),
            "angle_el":  self.p_angle_el.value(),
            "angle_az":  self.p_angle_az.value(),
            "v0":        self.p_v0.value(),
            "drag":      self.chk_drag.isChecked(),
        }

    # ── RUN DEFAULTS ──────────────────────────────────────────────────────────

    def _run_defaults(self):
        self.p_m_total.set_value(DEFAULTS["m_total"])
        self.p_m_fuel.set_value(DEFAULTS["m_fuel"])
        self.p_thrust.set_value(DEFAULTS["thrust"])
        self.p_burn_time.set_value(DEFAULTS["burn_time"])
        self.p_Cd.set_value(DEFAULTS["Cd"])
        self.p_A.set_value(DEFAULTS["A"])
        self.p_angle_el.set_value(DEFAULTS["angle_el"])
        self.p_angle_az.set_value(DEFAULTS["angle_az"])
        self.p_v0.set_value(DEFAULTS["v0"])
        self.p_h.set_value(DEFAULTS["h"])
        self.chk_drag.setChecked(DEFAULTS["drag"])
        self.chk_3d.setChecked(DEFAULTS["mode_3d"])
        self._run_sim()

    # ── RUN SIMULATION ────────────────────────────────────────────────────────

    def _run_sim(self):
        params = self._collect_params()
        if params is None:
            return
        h = self.p_h.value()
        self._last_params = params
        self._last_h      = h
        self._anim_obj    = None

        self.status_lbl.setText("Simulating…")
        self.progress.setVisible(True)

        self._worker = SimWorker(params, h)
        self._worker.finished.connect(self._on_sim_done)
        self._worker.error.connect(self._on_sim_error)
        self._worker.start()

    def _on_sim_error(self, msg):
        self.progress.setVisible(False)
        self.status_lbl.setText(f"Error: {msg}")
        QMessageBox.critical(self, "Simulation Error", msg)

    def _on_sim_done(self, euler_res, rk4_res):
        self.euler_res = euler_res
        self.rk4_res   = rk4_res
        self.progress.setVisible(False)
        self.status_lbl.setText(
            f"Done — RK4: max alt {rk4_res['max_alt']:.1f} m, "
            f"range {rk4_res['total_range']:.1f} m"
        )
        self._update_results_bar(rk4_res)

        # Trajectory plot
        if self.chk_3d.isChecked():
            self._plot_trajectory_3d()
        else:
            self._plot_trajectory_2d()

        # Optionally save trajectory PNG
        if self.chk_save_traj.isChecked():
            self._save_trajectory_png()

        # Step-size study
        if self.chk_step.isChecked():
            self._plot_step_study()

    def _update_results_bar(self, res):
        for key, lbl in self.result_labels.items():
            lbl.setText(f"{res[key]:.2f}")

    # ── AXIS STYLING ──────────────────────────────────────────────────────────

    def _style_ax(self, ax, is3d=False):
        ax.set_facecolor(BG2)
        ax.tick_params(colors=MUTED, labelsize=8)
        if is3d:
            ax.xaxis.pane.fill = False
            ax.yaxis.pane.fill = False
            ax.zaxis.pane.fill = False
            for pane in [ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane]:
                pane.set_edgecolor(BORDER)
            ax.grid(True, color=BORDER, alpha=0.3)
        else:
            for sp in ax.spines.values():
                sp.set_edgecolor(BORDER)
            ax.grid(True, color=BORDER, alpha=0.4)

    # ── TRAJECTORY PLOTS ──────────────────────────────────────────────────────

    def _plot_trajectory_2d(self):
        fig = self.canvas_traj.fig; fig.clear()
        ax  = fig.add_subplot(111); self._style_ax(ax)

        rr  = self.rk4_res;  er = self.euler_res
        bi  = rr["burnout_idx"]
        st  = rr["states"]
        h2d = np.sqrt(st[:,0]**2 + st[:,2]**2)

        ax.plot(h2d[:bi+1], st[:bi+1,1], color=ORANGE, lw=2.2, label="Thrust (RK4)")
        ax.plot(h2d[bi:],   st[bi:,1],   color=BLUE,   lw=2.2, label="Coast (RK4)")

        est = er["states"]
        eh2 = np.sqrt(est[:,0]**2 + est[:,2]**2)
        ax.plot(eh2, est[:,1], color=PURPLE, lw=1.5, ls="--", alpha=0.8, label="Euler")

        ax.plot(h2d[bi], st[bi,1], "o", color=WHITE, ms=7, zorder=5)
        ax.annotate("burnout", xy=(h2d[bi], st[bi,1]),
                    xytext=(h2d[bi]+80, st[bi,1]+50),
                    color=WHITE, fontsize=8,
                    arrowprops=dict(arrowstyle="->", color=WHITE, lw=0.8))
        ax.plot(h2d[-1], 0, "v", color=GREEN, ms=9, zorder=5, label="Landing")

        ax.set_xlabel("Horizontal Range (m)", color=MUTED, fontsize=9)
        ax.set_ylabel("Altitude (m)",          color=MUTED, fontsize=9)
        ax.set_title("Rocket Trajectory — Euler vs RK4", color=WHITE, fontsize=11, pad=8)
        ax.set_ylim(bottom=0)
        ax.legend(facecolor=CARD, edgecolor=BORDER, labelcolor=WHITE, fontsize=8)
        fig.tight_layout()
        self.canvas_traj.draw()
        self._switch_tab("Trajectory")

    def _plot_trajectory_3d(self):
        fig = self.canvas_traj.fig; fig.clear()
        ax  = fig.add_subplot(111, projection="3d"); self._style_ax(ax, is3d=True)

        rr = self.rk4_res; er = self.euler_res
        bi = rr["burnout_idx"]; st = rr["states"]

        ax.plot(st[:bi+1,0], st[:bi+1,2], st[:bi+1,1], color=ORANGE, lw=2, label="Thrust (RK4)")
        ax.plot(st[bi:,0],   st[bi:,2],   st[bi:,1],   color=BLUE,   lw=2, label="Coast (RK4)")
        es = er["states"]
        ax.plot(es[:,0], es[:,2], es[:,1], color=PURPLE, lw=1.5, ls="--", alpha=0.8, label="Euler")
        ax.plot(st[:,0], st[:,2], np.zeros(len(st)), color="#334155", lw=1, ls=":", alpha=0.5)
        ax.scatter(st[-1,0], st[-1,2], 0, marker="v", color=GREEN, s=60, label="Landing")

        ax.set_xlabel("X (m)", color=MUTED, labelpad=6, fontsize=8)
        ax.set_ylabel("Z (m)", color=MUTED, labelpad=6, fontsize=8)
        ax.set_zlabel("Alt (m)", color=MUTED, labelpad=6, fontsize=8)
        ax.set_title("3D Trajectory — Euler vs RK4", color=WHITE, fontsize=11)
        ax.legend(facecolor=CARD, edgecolor=BORDER, labelcolor=WHITE, fontsize=8)
        fig.tight_layout()
        self.canvas_traj.draw()
        self._switch_tab("Trajectory")

    def _plot_step_study(self):
        fig = self.canvas_step.fig; fig.clear()
        ax  = fig.add_subplot(111); self._style_ax(ax)

        p = self._last_params
        for i, h in enumerate([0.1, 0.05, 0.01]):
            for method, colors in [
                ("euler", ["#FBBF24","#F97316","#EF4444"]),
                ("rk4",   ["#7DD3FC","#38BDF8","#0EA5E9"]),
            ]:
                res = simulate(p, h, method)
                st  = res["states"]
                hz  = np.sqrt(st[:,0]**2 + st[:,2]**2)
                ax.plot(hz, st[:,1], color=colors[i], lw=1.5,
                        label=f"h={h}s ({method.upper()})", alpha=0.85)

        ax.set_xlabel("Range (m)",    color=MUTED, fontsize=9)
        ax.set_ylabel("Altitude (m)", color=MUTED, fontsize=9)
        ax.set_title("Step-Size Convergence — Euler vs RK4", color=WHITE, fontsize=11, pad=8)
        ax.set_ylim(bottom=0)
        ax.legend(facecolor=CARD, edgecolor=BORDER, labelcolor=WHITE, fontsize=8, ncol=2)
        fig.tight_layout()
        self.canvas_step.draw()
        self._switch_tab("Step-Size Study")

    # ── SAVE TRAJECTORY PNG ───────────────────────────────────────────────────

    def _save_trajectory_png(self):
        """Prompt the user for a save location and write the current trajectory figure."""
        mode = "3d" if self.chk_3d.isChecked() else "2d"
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Trajectory Plot",
            f"trajectory_{mode}.png",
            "PNG Image (*.png)"
        )
        if not path:
            return
        try:
            self.canvas_traj.fig.savefig(path, dpi=150,
                                         facecolor=self.canvas_traj.fig.get_facecolor())
            self.status_lbl.setText(f"Trajectory saved: {path}")
        except Exception as exc:
            QMessageBox.critical(self, "Save Error", str(exc))

    # ── ANIMATION ─────────────────────────────────────────────────────────────

    def _run_animation(self):
        if self.rk4_res is None:
            QMessageBox.information(self, "No Data", "Run a simulation first.")
            return

        self._switch_tab("Animation")
        self.status_lbl.setText("Building animation…")
        QApplication.processEvents()

        if self.chk_3d.isChecked():
            self._animate_3d()
        else:
            self._animate_2d()

        # Optionally save immediately after building
        if self.chk_save_anim.isChecked():
            self._save_animation()

    def _animate_2d(self):
        rr  = self.rk4_res
        st  = rr["states"]; bi = rr["burnout_idx"]; ts = rr["times"]
        h2d = np.sqrt(st[:,0]**2 + st[:,2]**2)
        alt = st[:,1]

        n_frames = min(280, len(st))
        idx      = np.linspace(0, len(st)-1, n_frames, dtype=int)

        fig = self.canvas_anim.fig; fig.clear()
        ax  = fig.add_subplot(111)

        # Axes limits — keep some ground visible below y=0
        xpad = h2d.max() * 0.06
        ypad = alt.max() * 0.22
        xmin_v, xmax_v = -xpad, h2d.max() + xpad
        ymin_v, ymax_v = -alt.max() * 0.04, alt.max() + ypad

        ax.set_xlim(xmin_v, xmax_v)
        ax.set_ylim(ymin_v, ymax_v)
        ax.set_aspect("auto")
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title("Rocket Flight — 2D Scene (RK4)", color=WHITE, fontsize=11, pad=6)
        fig.patch.set_facecolor(BG)
        ax.set_facecolor(BG)
        for sp in ax.spines.values():
            sp.set_visible(False)

        # Persistent trail lines (drawn above scene, below rocket)
        trail_t, = ax.plot([], [], color=ORANGE, lw=2.0, alpha=0.75, zorder=5)
        trail_c, = ax.plot([], [], color=BLUE,   lw=2.0, alpha=0.75, zorder=5)

        # Info overlay
        info_txt = ax.text(
            0.02, 0.97, "", transform=ax.transAxes,
            color=WHITE, fontsize=9, va="top",
            bbox=dict(boxstyle="round,pad=0.3", facecolor=CARD,
                      edgecolor=BORDER, alpha=0.75)
        )

        rocket_scale    = alt.max() * 0.05
        scene_artists   = []
        rocket_artists  = []

        def init():
            trail_t.set_data([], [])
            trail_c.set_data([], [])
            for a in scene_artists:  _safe_remove(a)
            for a in rocket_artists: _safe_remove(a)
            scene_artists.clear(); rocket_artists.clear()
            info_txt.set_text("")
            return trail_t, trail_c, info_txt

        def update(frame):
            fi   = idx[frame]
            mask = np.arange(fi+1)
            trail_t.set_data(h2d[mask[mask <= bi]], alt[mask[mask <= bi]])
            trail_c.set_data(h2d[mask[mask >  bi]], alt[mask[mask >  bi]])

            # Heading: tangent to trajectory
            if fi > 0:
                dx_ = h2d[fi] - h2d[max(0,fi-1)]
                dy_ = alt[fi]  - alt[max(0,fi-1)]
                heading = math.atan2(dy_, dx_) if abs(dx_)+abs(dy_) > 1e-6 else math.pi/2
            else:
                heading = math.radians(self._last_params["angle_el"])

            # Redraw scene every frame (clouds drift)
            for a in scene_artists:  _safe_remove(a)
            scene_artists.clear()
            new_scene = draw_scene_2d(
                ax,
                x_range=(xmin_v, xmax_v),
                y_range=(ymin_v, ymax_v),
                frame_idx=frame
            )
            scene_artists.extend(new_scene)

            # Redraw rocket
            for a in rocket_artists: _safe_remove(a)
            rocket_artists.clear()
            new_rocket = draw_rocket_2d(
                ax, h2d[fi], alt[fi], heading,
                scale=rocket_scale,
                thrust_on=(fi <= bi),
                frame_idx=frame
            )
            rocket_artists.extend(new_rocket)

            phase = "Thrust" if fi <= bi else "Coast"
            spd   = float(np.linalg.norm(st[fi, 3:6]))
            info_txt.set_text(
                f"t = {ts[fi]:.1f} s  |  Alt = {alt[fi]:.0f} m  "
                f"|  Spd = {spd:.0f} m/s  |  {phase}"
            )
            return [trail_t, trail_c, info_txt] + scene_artists + rocket_artists

        self._anim_obj = animation.FuncAnimation(
            fig, update, frames=n_frames, init_func=init,
            blit=False, interval=40, repeat=False
        )
        self.canvas_anim.draw()
        self._anim_mode = "2d"
        self.status_lbl.setText("Animation ready.")

    def _animate_3d(self):
        rr = self.rk4_res
        st = rr["states"]; bi = rr["burnout_idx"]; ts = rr["times"]
        xs, ys, zs = st[:,0], st[:,1], st[:,2]

        n_frames = min(220, len(st))
        idx      = np.linspace(0, len(st)-1, n_frames, dtype=int)

        fig = self.canvas_anim.fig; fig.clear()
        ax  = fig.add_subplot(111, projection="3d")
        fig.patch.set_facecolor(BG)
        # Sky colour fills the entire 3-D axes background
        ax.set_facecolor("#3A7DC9")

        # Axis limits with padding
        xpad = max((xs.max()-xs.min())*0.12, 50)
        zpad = max((zs.max()-zs.min())*0.12, 50)
        x_range = (xs.min()-xpad, xs.max()+xpad)
        z_range = (zs.min()-zpad, zs.max()+zpad)
        y_max   = ys.max()*1.18 if ys.max() > 0 else 100

        ax.set_xlim(*x_range); ax.set_ylim(*z_range); ax.set_zlim(0, y_max)
        ax.set_xlabel("X (m)",   color=MUTED, fontsize=8, labelpad=4)
        ax.set_ylabel("Z (m)",   color=MUTED, fontsize=8, labelpad=4)
        ax.set_zlabel("Alt (m)", color=MUTED, fontsize=8, labelpad=4)
        ax.set_title("Rocket Flight — 3D Scene (RK4)", color=WHITE, fontsize=11)
        ax.tick_params(colors=MUTED, labelsize=7)
        ax.xaxis.pane.fill = False
        ax.yaxis.pane.fill = False
        ax.zaxis.pane.fill = False
        ax.xaxis.pane.set_edgecolor("none")
        ax.yaxis.pane.set_edgecolor("none")
        ax.zaxis.pane.set_edgecolor("none")
        ax.grid(False)
        ax.view_init(elev=22, azim=-60)   # good angle showing ground + sky

        trail_t, = ax.plot([], [], [], color=ORANGE, lw=2, alpha=0.8, zorder=6)
        trail_c, = ax.plot([], [], [], color=BLUE,   lw=2, alpha=0.8, zorder=6)
        shadow,  = ax.plot([], [], [], color="#4A6741", lw=1.5, ls="--", alpha=0.6, zorder=4)
        info_txt  = ax.text2D(0.02, 0.97, "", transform=ax.transAxes,
                              color=WHITE, fontsize=8,
                              bbox=dict(boxstyle="round,pad=0.3", facecolor=CARD,
                                        edgecolor=BORDER, alpha=0.75))

        rocket_scale = max(ys.max()*0.055, 40.0)
        scene_colls  = []
        poly_colls   = []

        def _s3(line, xd, yd, zd):
            line.set_data(xd, yd); line.set_3d_properties(zd)

        def init():
            for pc in scene_colls:  _safe_remove(pc)
            for pc in poly_colls:   _safe_remove(pc)
            scene_colls.clear(); poly_colls.clear()
            _s3(trail_t,[],[],[]);  _s3(trail_c,[],[],[]);  _s3(shadow,[],[],[])
            info_txt.set_text("")
            return trail_t, trail_c, shadow, info_txt

        def update(frame):
            fi = idx[frame]
            ti = np.arange(fi+1)[np.arange(fi+1) <= bi]
            ci = np.arange(fi+1)[np.arange(fi+1) >  bi]
            _s3(trail_t, xs[ti], zs[ti], ys[ti])
            _s3(trail_c, xs[ci], zs[ci], ys[ci])
            _s3(shadow,  xs[:fi+1], zs[:fi+1], np.zeros(fi+1))

            # Redraw scene (clouds drift)
            for pc in scene_colls: _safe_remove(pc)
            scene_colls.clear()
            new_scene = draw_scene_3d(ax, x_range, z_range, y_max, frame_idx=frame)
            scene_colls.extend(new_scene)

            # Redraw rocket
            for pc in poly_colls: _safe_remove(pc)
            poly_colls.clear()
            vel = st[fi, 3:6] if fi > 0 else _initial_vel(self._last_params)
            add_rocket_3d(ax, xs[fi], ys[fi], zs[fi],
                          vel, rocket_scale,
                          thrust_on=(fi <= bi),
                          poly_colls=poly_colls,
                          frame_idx=frame)

            phase = "Thrust" if fi <= bi else "Coast"
            spd   = float(np.linalg.norm(st[fi, 3:6]))
            info_txt.set_text(
                f"t = {ts[fi]:.1f} s  |  Alt = {ys[fi]:.0f} m  "
                f"|  Spd = {spd:.0f} m/s  |  {phase}"
            )
            return [trail_t, trail_c, shadow, info_txt] + scene_colls + poly_colls

        self._anim_obj = animation.FuncAnimation(
            fig, update, frames=n_frames, init_func=init,
            blit=False, interval=50, repeat=False
        )
        self.canvas_anim.draw()
        self._anim_mode = "3d"
        self.status_lbl.setText("Animation ready.")

    # ── SAVE ANIMATION ────────────────────────────────────────────────────────

    def _save_animation(self):
        if self._anim_obj is None:
            QMessageBox.information(self, "No Animation",
                                    "Build an animation first with the Animate button.")
            return

        fmt = self.fmt_combo.currentText().lower()
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Animation",
            f"rocket_animation_{self._anim_mode}.{fmt}",
            f"Animation (*.{fmt})"
        )
        if not path:
            return

        self.status_lbl.setText("Saving animation…")
        self.progress.setVisible(True)
        QApplication.processEvents()

        try:
            if fmt == "mp4":
                writer = animation.FFMpegWriter(fps=25, bitrate=1800)
            else:
                writer = animation.PillowWriter(fps=25)
            self._anim_obj.save(path, writer=writer)
            self.status_lbl.setText(f"Saved: {path}")
        except Exception as exc:
            QMessageBox.critical(
                self, "Save Error",
                f"Could not save animation:\n{exc}\n\n"
                "For MP4, make sure ffmpeg is installed."
            )
            self.status_lbl.setText("Save failed.")
        finally:
            self.progress.setVisible(False)


# ─────────────────────────────────────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _safe_remove(artist):
    try:
        artist.remove()
    except Exception:
        pass


def _initial_vel(params):
    el = math.radians(params["angle_el"])
    az = math.radians(params["angle_az"])
    return [math.cos(el)*math.cos(az), math.sin(el), math.cos(el)*math.sin(az)]

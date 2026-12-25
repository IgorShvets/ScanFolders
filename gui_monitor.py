#!/usr/bin/env python3
"""
Directory Monitor — monitor for catalog changes.

Dark GUI built purely on the tkinter standard library —
no extra dependencies.
"""

import os
import sys
import subprocess
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import datetime
import json
import shutil
import threading
from pathlib import Path

from i18n import (t, set_language, get_language, LANG_CODES,
                  NATIVE_NAMES, THEME_TRANS_KEY)

# ----------------------------------------------------------------------------
# Palette & themes
# ----------------------------------------------------------------------------
class Colors:
    """Mutable palette; apply_theme() rewrites these class attributes."""
    BG          = "#05060a"   # deep void black
    PANEL       = "#0b0d14"   # main panel
    PANEL_2     = "#10131d"   # slightly lighter panel
    PANEL_3     = "#161a28"   # hover / raised surface
    BORDER      = "#23283d"   # subtle steel border
    BORDER_HI   = "#3d4460"   # bright steel border
    MIRROR      = "#c9d1ff"   # bright highlight
    TEXT        = "#e8ecf7"   # main text (moonlight)
    TEXT_DIM    = "#7a819c"   # dim secondary text
    ACCENT      = "#6ee7ff"   # neon cyan
    ACCENT_2    = "#a78bfa"   # violet glow
    GREEN       = "#4ade80"   # added
    RED         = "#f87171"   # removed
    ORANGE      = "#fbbf24"   # modified
    HEADER_A    = "#0c0f1a"   # gradient start
    HEADER_B    = "#1c2236"   # gradient end
    STATUS_BG   = "#07080f"   # status bar background
    GLOW        = "#123a4a"   # under-glow line
    TRACK_EMPTY = "#0b0d16"   # empty progress track
    BTN_HOVER        = "#0f2f3d"  # button hover surface
    BTN_HOVER_ACCENT = "#8ff0ff"  # accent button hover
    THEME_NAME   = "Чёрное зеркало"


THEMES = {
    "Чёрное зеркало": {
        "BG": "#05060a", "PANEL": "#0b0d14", "PANEL_2": "#10131d",
        "PANEL_3": "#161a28", "BORDER": "#23283d", "BORDER_HI": "#3d4460",
        "MIRROR": "#c9d1ff", "TEXT": "#e8ecf7", "TEXT_DIM": "#7a819c",
        "ACCENT": "#6ee7ff", "ACCENT_2": "#a78bfa",
        "GREEN": "#4ade80", "RED": "#f87171", "ORANGE": "#fbbf24",
        "HEADER_A": "#0c0f1a", "HEADER_B": "#1c2236",
        "STATUS_BG": "#07080f", "GLOW": "#123a4a",
        "TRACK_EMPTY": "#0b0d16",
        "BTN_HOVER": "#0f2f3d", "BTN_HOVER_ACCENT": "#8ff0ff",
    },
    "Белая": {
        "BG": "#ffffff", "PANEL": "#f4f6fa", "PANEL_2": "#e9edf4",
        "PANEL_3": "#dde3ee", "BORDER": "#cdd4e0", "BORDER_HI": "#aab4c6",
        "MIRROR": "#dfe8ff", "TEXT": "#1f2430", "TEXT_DIM": "#68718a",
        "ACCENT": "#2563eb", "ACCENT_2": "#7c3aed",
        "GREEN": "#16a34a", "RED": "#dc2626", "ORANGE": "#d97706",
        "HEADER_A": "#eef3ff", "HEADER_B": "#dce6fb",
        "STATUS_BG": "#eef1f7", "GLOW": "#c3d4f7",
        "TRACK_EMPTY": "#e2e7f0",
        "BTN_HOVER": "#dde3ee", "BTN_HOVER_ACCENT": "#bfdbfe",
    },
    "Бежевая": {
        "BG": "#f3ead8", "PANEL": "#f8f1e3", "PANEL_2": "#ece0c8",
        "PANEL_3": "#e0d0b0", "BORDER": "#c8b48e", "BORDER_HI": "#ad9468",
        "MIRROR": "#fff6e0", "TEXT": "#3e3323", "TEXT_DIM": "#8b7a5c",
        "ACCENT": "#b06a30", "ACCENT_2": "#7e6aa8",
        "GREEN": "#5a8a4a", "RED": "#b04545", "ORANGE": "#c08a2e",
        "HEADER_A": "#efe3cb", "HEADER_B": "#dfcda9",
        "STATUS_BG": "#ece0c8", "GLOW": "#c8b48e",
        "TRACK_EMPTY": "#e0d0b0",
        "BTN_HOVER": "#e0d0b0", "BTN_HOVER_ACCENT": "#e8c9a0",
    },
    "Тёплый закат": {
        "BG": "#1c0f16", "PANEL": "#261420", "PANEL_2": "#301a28",
        "PANEL_3": "#3c2231", "BORDER": "#552c3a", "BORDER_HI": "#774152",
        "MIRROR": "#ffd9c4", "TEXT": "#ffe9d9", "TEXT_DIM": "#c79a8c",
        "ACCENT": "#ff7a45", "ACCENT_2": "#ff4f81",
        "GREEN": "#86c06e", "RED": "#ff6b6b", "ORANGE": "#ffb347",
        "HEADER_A": "#2a1220", "HEADER_B": "#4d1e2e",
        "STATUS_BG": "#22101a", "GLOW": "#7a2f3f",
        "TRACK_EMPTY": "#2a1520",
        "BTN_HOVER": "#46232f", "BTN_HOVER_ACCENT": "#ffa070",
    },
}


def apply_theme(name):
    """Activate a theme by rewriting the mutable Colors palette."""
    if name not in THEMES:
        name = "Чёрное зеркало"
    for key, value in THEMES[name].items():
        setattr(Colors, key, value)
    Colors.THEME_NAME = name


F_TITLE    = ("Segoe UI Semibold", 22)
F_SUB      = ("Segoe UI", 10)
F_BUTTON   = ("Segoe UI Semibold", 10)
F_MONO     = ("Cascadia Code", 10)
F_MONO_SM  = ("Cascadia Code", 9)
F_STATUS   = ("Segoe UI", 9)


# ----------------------------------------------------------------------------
# Custom widgets
# ----------------------------------------------------------------------------
class GradientHeader(tk.Canvas):
    """Gradient header with glow line."""

    def __init__(self, parent, title, subtitle):
        super().__init__(parent, height=86, highlightthickness=0,
                         bg=Colors.BG, bd=0)
        self._title = title
        self._subtitle = subtitle
        self.bind("<Configure>", self._draw)

    def _draw(self, event=None):
        self.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        if w <= 1:
            return

        # vertical gradient between the theme's header colors
        ca = self._parse_hex(Colors.HEADER_A)
        cb = self._parse_hex(Colors.HEADER_B)
        steps = h
        for i in range(steps):
            t = i / max(steps - 1, 1)
            r = int(self._lerp(ca[0], cb[0], t))
            g = int(self._lerp(ca[1], cb[1], t))
            b = int(self._lerp(ca[2], cb[2], t))
            self.create_rectangle(0, i, w, i + 1,
                                 fill=f"#{r:02x}{g:02x}{b:02x}",
                                 outline="")

        # highlight line near the top edge
        self.create_rectangle(0, 0, w, 1, fill=Colors.BORDER_HI, outline="")

        # glow line at the bottom of the header
        self.create_rectangle(0, h - 3, w, h - 2, fill=Colors.GLOW, outline="")
        self.create_rectangle(0, h - 2, w, h - 1, fill=Colors.ACCENT, outline="")
        # fade the glow toward the right
        fade_w = w // 3
        self.create_rectangle(w - fade_w, h - 2, w, h - 1,
                              fill=Colors.ACCENT_2, outline="")

        self.create_text(20, h // 2 - 12, anchor="w", text=self._title,
                         font=F_TITLE, fill=Colors.TEXT)
        self.create_text(21, h // 2 + 16, anchor="w", text=self._subtitle,
                         font=F_SUB, fill=Colors.ACCENT)

    @staticmethod
    def _lerp(a, b, t):
        return round(a + (b - a) * t)

    @staticmethod
    def _parse_hex(color):
        color = color.lstrip("#")
        return tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))


class ToolTip:
    """A tiny hover tooltip for buttons: shows a dark plate with a
    short description below the widget."""

    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self._top = None
        widget._tip_top = None
        widget.bind("<Enter>", self._show, add="+")
        widget.bind("<Leave>", self._hide, add="+")
        widget.bind("<Button-1>", self._hide, add="+")

    def _show(self, _=None):
        if self._top is not None:
            return
        w = self.widget
        self._top = top = tk.Toplevel(w)
        top.wm_overrideredirect(True)
        top.configure(bg=Colors.ACCENT)
        plate = tk.Label(top, text=self.text, font=F_SUB,
                         bg=Colors.PANEL_3, fg=Colors.TEXT,
                         justify=tk.LEFT, wraplength=320, bd=0,
                         padx=10, pady=5)
        plate.pack(padx=1, pady=1)
        top.update_idletasks()
        x = w.winfo_rootx()
        y = w.winfo_rooty() + w.winfo_height() + 4
        top.wm_geometry(f"+{x}+{y}")
        w._tip_top = top

    def _hide(self, _=None):
        top, self._top = self._top, None
        self.widget._tip_top = None
        if top is not None:
            top.destroy()


class MirrorButton(tk.Label):
    """Flat glossy button that lights up like polished steel on hover."""

    def __init__(self, parent, text, command, accent=False, tip=None):
        self._command = command
        self._accent = accent
        self._tip_text = tip or ""
        base = Colors.ACCENT if accent else Colors.PANEL_2
        fg = Colors.BG if accent else Colors.TEXT
        hover = Colors.BTN_HOVER if not accent else Colors.BTN_HOVER_ACCENT

        super().__init__(parent, text=text, font=F_BUTTON,
                         bg=base, fg=fg,
                         activebackground=hover, activeforeground=fg,
                         padx=18, pady=9, cursor="hand2", bd=0,
                         highlightthickness=1,
                         highlightbackground=Colors.BORDER,
                         highlightcolor=Colors.BORDER)
        self._base = base
        self._hover = hover
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)
        self._tooltip = ToolTip(self, tip) if tip else None

    def _on_enter(self, _):
        self.configure(bg=self._hover,
                      highlightbackground=Colors.ACCENT if self._accent
                      else Colors.BORDER_HI)

    def _on_leave(self, _):
        self.configure(bg=self._base, highlightbackground=Colors.BORDER)

    def _on_click(self, _):
        if self._command:
            self._command()


class NeonStatusBar(tk.Frame):
    """Thin status bar with a glowing accent dot and progress bar."""

    def __init__(self, parent):
        super().__init__(parent, bg=Colors.STATUS_BG, bd=0)
        self._var = tk.StringVar(value=t("status_ready"))
        self._dot = tk.Canvas(self, width=10, height=10,
                               bg=Colors.STATUS_BG, highlightthickness=0, bd=0)
        self._dot.pack(side=tk.LEFT, padx=(12, 6), pady=7)
        self._dot.create_oval(2, 2, 8, 8, fill=Colors.ACCENT, outline="")
        tk.Label(self, textvariable=self._var, font=F_STATUS,
                 bg=Colors.STATUS_BG, fg=Colors.TEXT_DIM,
                 anchor="w").pack(side=tk.LEFT, fill=tk.X,
                                  expand=True, pady=7)

        # thin progress track on the right (hidden until scanning starts)
        self._progress_canvas = tk.Canvas(self, width=160, height=8,
                                          bg=Colors.STATUS_BG, bd=0,
                                          highlightthickness=1,
                                          highlightbackground=Colors.BORDER)
        self._progress_canvas.pack(side=tk.RIGHT, padx=(8, 16), pady=6)
        self._last_percent = None

    def set(self, text):
        self._var.set(text.upper())

    def set_progress(self, percent):
        """Draw the thin progress bar; percent=None hides it."""
        if percent is None:
            self._progress_canvas.delete("all")
            self._last_percent = None
            return
        percent = max(0, min(100, int(percent)))
        if percent == self._last_percent:
            return
        self._last_percent = percent
        canvas = self._progress_canvas
        canvas.delete("all")
        width = max(int(canvas.winfo_width()), 160)
        filled = width * percent // 100
        # glow under the filled part
        canvas.create_rectangle(0, 0, filled, 8,
                                fill=Colors.GLOW, outline="")
        canvas.create_rectangle(0, 0, filled, 8,
                                fill=Colors.ACCENT, outline="")
        if filled < width:
            canvas.create_rectangle(filled, 0, width, 8,
                                    fill=Colors.TRACK_EMPTY, outline="")


# ----------------------------------------------------------------------------
# Main application
# ----------------------------------------------------------------------------
def app_icon_path():
    """Path to icon.ico: works from source and from a PyInstaller bundle."""
    candidates = []
    base = getattr(sys, "_MEIPASS", None)
    if base:
        candidates.append(os.path.join(base, "icon.ico"))
    here = os.path.dirname(os.path.abspath(__file__))
    candidates.append(os.path.join(here, "icon.ico"))
    candidates.append(os.path.join(os.getcwd(), "icon.ico"))
    for path in candidates:
        if path and os.path.isfile(path):
            return path
    return None


def set_window_icon(root):
    """Attach the app icon to the main window (Windows .ico)."""
    path = app_icon_path()
    if not path:
        return
    try:
        root.iconbitmap(path)
    except tk.TclError:
        pass  # not Windows / bad file — just keep the default icon


class DirectoryMonitorGUI:
    def __init__(self, root):
        cfg = self._read_config()
        set_language(cfg.get("language") or "ru")
        apply_theme(cfg.get("theme") or "Чёрное зеркало")
        self.root = root
        self.root.title(t("app_title"))
        set_window_icon(self.root)
        self.root.geometry("980x680")
        self.root.minsize(820, 560)
        self.root.configure(bg=Colors.BG)

        self._configure_ttk()
        self._build_layout()
        self._status_default = t("status_ready")

        self.monitor = None
        # анимация сканирования в информационной панели
        self._scan_anim_id = None
        self._scan_anim_active = False
        self._scan_anim_phase = 0
        self._scan_percent = 0
        self._prefill_directory_from_config()
        self._autoload_history_on_startup()

    # ------------------------------------------------------------------ ttk
    def _configure_ttk(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(".", background=Colors.PANEL,
                        foreground=Colors.TEXT, fieldbackground=Colors.PANEL_2,
                        bordercolor=Colors.BORDER, lightcolor=Colors.PANEL,
                        darkcolor=Colors.PANEL)
        style.configure("Vertical.TScrollbar", background=Colors.PANEL_3,
                        troughcolor=Colors.BG, bordercolor=Colors.BG,
                        arrowcolor=Colors.TEXT_DIM)
        style.map("Vertical.TScrollbar",
                  background=[("active", Colors.BORDER_HI)])

    # ------------------------------------------------------------------ layout
    def _build_layout(self):
        # ----- status bar (packed FIRST so it always stays visible:
        # tkinter places earlier-packed widgets on the outermost edge)
        self.status = NeonStatusBar(self.root)
        self.status.pack(fill=tk.X, side=tk.BOTTOM)

        # ----- header
        header = GradientHeader(
            self.root,
            t("header_title"),
            t("header_subtitle"),
        )
        header.pack(fill=tk.X, side=tk.TOP)

        # ----- main body
        body = tk.Frame(self.root, bg=Colors.BG)
        body.pack(fill=tk.BOTH, expand=True, padx=16, pady=(14, 6))
        body.columnconfigure(0, weight=1)
        body.rowconfigure(2, weight=1)

        # ----- path row
        path_row = tk.Frame(body, bg=Colors.BG)
        path_row.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        path_row.columnconfigure(1, weight=1)

        tk.Label(path_row, text=t("lbl_directory"), font=F_SUB,
                 bg=Colors.BG, fg=Colors.ACCENT_2,
                 anchor="w").grid(row=0, column=0, columnspan=3,
                                 sticky="w", pady=(0, 4))

        self.directory_var = tk.StringVar()
        self.dir_entry = tk.Entry(path_row, textvariable=self.directory_var,
                                  font=F_MONO, bg=Colors.PANEL_2,
                                  fg=Colors.TEXT, insertbackground=Colors.ACCENT,
                                  relief="flat", highlightthickness=1,
                                  highlightbackground=Colors.BORDER,
                                  highlightcolor=Colors.ACCENT)
        self.dir_entry.grid(row=1, column=0, columnspan=2,
                            sticky="ew", padx=(0, 8), ipady=7)

        MirrorButton(path_row, t("btn_browse"), self.browse_directory,
                     tip=t("tip_browse")).grid(row=1, column=2, sticky="e")

        # ----- action buttons
        actions = tk.Frame(body, bg=Colors.BG)
        actions.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        MirrorButton(actions, t("btn_scan"), self.save_state_thread,
                     accent=True, tip=t("tip_scan")
                     ).pack(side=tk.LEFT, padx=(0, 8))
        MirrorButton(actions, t("btn_compare"), self.compare_with_previous,
                     tip=t("tip_compare")).pack(side=tk.LEFT, padx=(0, 8))
        MirrorButton(actions, t("btn_history"), self.view_history,
                     tip=t("tip_history")).pack(side=tk.LEFT, padx=(0, 8))
        MirrorButton(actions, t("btn_report"), self.generate_report,
                     tip=t("tip_report")).pack(side=tk.LEFT, padx=(0, 8))
        MirrorButton(actions, t("btn_dirs"), self.open_dirs_window,
                     tip=t("tip_dirs")).pack(side=tk.LEFT, padx=(0, 24))
        MirrorButton(actions, t("btn_settings"), self.open_settings,
                     tip=t("tip_settings")).pack(side=tk.LEFT)

        # ----- results panel
        panel = tk.Frame(body, bg=Colors.PANEL, highlightthickness=1,
                         highlightbackground=Colors.BORDER, bd=0)
        panel.grid(row=2, column=0, sticky="nsew")
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(0, weight=1)

        self.output_text = tk.Text(panel, wrap=tk.WORD, font=F_MONO,
                                   height=10,
                                   bg=Colors.PANEL, fg=Colors.TEXT,
                                   insertbackground=Colors.ACCENT,
                                   relief="flat", bd=0,
                                   highlightthickness=0,
                                   padx=14, pady=12,
                                   selectbackground=Colors.BORDER_HI,
                                   selectforeground=Colors.TEXT)
        scrollbar = ttk.Scrollbar(panel, orient=tk.VERTICAL,
                                  command=self.output_text.yview)
        self.output_text.configure(yscrollcommand=scrollbar.set)
        self.output_text.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns", padx=(0, 2), pady=2)

        self.output_text.tag_configure("header", foreground=Colors.ACCENT,
                                       font=("Cascadia Code", 10, "bold"))
        self.output_text.tag_configure("added", foreground=Colors.GREEN)
        self.output_text.tag_configure("removed", foreground=Colors.RED)
        self.output_text.tag_configure("modified", foreground=Colors.ORANGE)
        self.output_text.tag_configure("dim", foreground=Colors.TEXT_DIM)
        self.output_text.tag_configure("scan_anim", foreground=Colors.ACCENT)

        # при смене пути в поле ввода чистим информационную панель,
        # чтобы данные старого каталога не смешивались с новым
        self.directory_var.trace_add("write", self._on_directory_change)

    def _on_directory_change(self, *_args):
        self._clear()

    # ------------------------------------------------------- scan animation
    ANIM_FRAMES = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
    ANIM_BAR_LEN = 28

    def _start_scan_animation(self):
        """Запускает живую анимированную строку прогресса в инфопанели."""
        self._stop_scan_animation()
        self._scan_anim_active = True
        self._scan_anim_phase = 0
        self._scan_percent = 0
        self._animate_scan_step()

    def _animate_scan_step(self):
        """Один кадр анимации: спиннер + полоса прогресса + проценты."""
        if not self._scan_anim_active:
            return
        self._scan_anim_phase += 1
        frame = self.ANIM_FRAMES[self._scan_anim_phase % len(self.ANIM_FRAMES)]
        percent = max(0, min(100, self._scan_percent))
        filled = self.ANIM_BAR_LEN * percent // 100
        bar = "█" * filled + "░" * (self.ANIM_BAR_LEN - filled)
        line = t("scan_anim", spinner=frame, bar=bar, percent=percent)
        w = self.output_text
        ranges = w.tag_ranges("scan_anim")
        if len(ranges) == 2:
            w.delete(ranges[0], ranges[1])
        w.insert(tk.END, line + "\n", ("scan_anim",))
        w.see(tk.END)
        self._scan_anim_id = self.root.after(90, self._animate_scan_step)

    def _stop_scan_animation(self):
        """Останавливает анимацию и убирает её строку из панели."""
        self._scan_anim_active = False
        if self._scan_anim_id is not None:
            self.root.after_cancel(self._scan_anim_id)
            self._scan_anim_id = None
        w = self.output_text
        ranges = w.tag_ranges("scan_anim")
        if len(ranges) == 2:
            w.delete(ranges[0], ranges[1])

    # ------------------------------------------------------------------ helpers
    def _log(self, text, tag=None):
        self.output_text.insert(tk.END, text + "\n", tag)
        self.output_text.see(tk.END)

    def _clear(self):
        self.output_text.delete("1.0", tk.END)

    def _banner(self, title):
        line = "═" * 56
        self._log(line, "header")
        self._log(f"  {title}", "header")
        self._log(line, "header")
        self._log("")

    # ------------------------------------------------------------------ actions
    def browse_directory(self):
        directory = filedialog.askdirectory()
        if directory:
            self.directory_var.set(directory)
            self.status.set(t("status_directory", path=directory))
            self._autoload_history()

    def _autoload_history_on_startup(self):
        """Quietly load history of the remembered directory at startup."""
        directory = self.directory_var.get().strip()
        if not directory or not Path(directory).is_dir():
            return
        self._autoload_history()

    def _autoload_history(self):
        """Show saved snapshots of the chosen directory, if any exist."""
        try:
            monitor = self.get_monitor_instance()
            if not monitor:
                return
            if monitor.get_log_files():
                self._render_history()
        except Exception:
            pass

    # ---------------------------------------------------------------- settings
    @staticmethod
    def _read_config():
        try:
            with open("config.json", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, ValueError):
            return {}

    def _save_config(self, cfg):
        with open("config.json", "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=4, ensure_ascii=False)

    def _prefill_directory_from_config(self):
        cfg = self._read_config()
        default_dir = str(cfg.get("last_directory") or
                          cfg.get("default_directory") or "").strip()
        if default_dir and not self.directory_var.get().strip():
            self.directory_var.set(default_dir)

    def _remember_last_directory(self, directory):
        """Persist the last successfully scanned directory."""
        directory = str(directory).strip()
        if not directory:
            return
        try:
            cfg = self._read_config()
            if cfg.get("last_directory") != directory:
                cfg["last_directory"] = directory
                self._save_config(cfg)
        except OSError:
            pass

    def _rebuild_ui(self):
        """Rebuild the main window so a new theme takes effect immediately."""
        dir_text = self.directory_var.get()
        for child in self.root.winfo_children():
            child.destroy()
        self.root.configure(bg=Colors.BG)
        self._configure_ttk()
        self._build_layout()
        self.directory_var.set(dir_text)
        self._status_default = t("status_ready")
        self.root.title(t("app_title"))
        self._log("⚙ " + t("settings_saved"), "added")

    def open_settings(self):
        """Dark settings dialog: default directory, logs folder, theme."""
        cfg = self._read_config()

        win = tk.Toplevel(self.root)
        win.title(t("settings_title"))
        win.configure(bg=Colors.BG)
        win.geometry("560x520")
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        frame = tk.Frame(win, bg=Colors.BG)
        frame.pack(fill=tk.BOTH, expand=True, padx=18, pady=16)
        frame.columnconfigure(0, weight=1)

        tk.Label(frame, text=t("settings_logs_dir"),
                 font=F_SUB, bg=Colors.BG, fg=Colors.ACCENT_2,
                 anchor="w").grid(row=2, column=0, columnspan=2,
                                 sticky="w", pady=(12, 4))

        raw_logs = str(cfg.get("log_directory") or "").strip()
        custom_logs_var = tk.StringVar(
            value=raw_logs if raw_logs and Path(raw_logs).is_absolute()
            else "")
        if not raw_logs or raw_logs.lower() == "@app":
            default_storage = t("storage_next_to_binary")
        elif raw_logs and Path(raw_logs).is_absolute():
            default_storage = t("storage_custom")
        else:
            default_storage = t("storage_in_scanned")
        storage_var = tk.StringVar(value=default_storage)

        storage_menu = tk.OptionMenu(frame, storage_var,
                                     t("storage_in_scanned"),
                                     t("storage_next_to_binary"),
                                     t("storage_custom"))
        storage_menu.configure(bg=Colors.PANEL_2, fg=Colors.TEXT,
                              activebackground=Colors.PANEL_3,
                              activeforeground=Colors.TEXT,
                              highlightthickness=1,
                              highlightbackground=Colors.BORDER,
                              highlightcolor=Colors.ACCENT,
                              font=F_SUB, bd=0)
        storage_menu["menu"].configure(bg=Colors.PANEL_2, fg=Colors.TEXT,
                                       activebackground=Colors.ACCENT,
                                       activeforeground=Colors.BG)
        storage_menu.grid(row=3, column=0, sticky="w", ipady=2)

        def _toggle_custom_logs(*_args):
            if storage_var.get() == t("storage_custom"):
                logs_entry.grid()
                logs_browse.grid(row=3, column=2, sticky="e", padx=(8, 0))
                logs_entry.focus_set()
            else:
                logs_entry.grid_remove()
                logs_browse.grid_remove()

        logs_entry = tk.Entry(frame, textvariable=custom_logs_var,
                              font=F_MONO,
                              bg=Colors.PANEL_2, fg=Colors.TEXT,
                              insertbackground=Colors.ACCENT, relief="flat",
                              highlightthickness=1,
                              highlightbackground=Colors.BORDER,
                              highlightcolor=Colors.ACCENT)
        logs_entry.grid(row=3, column=1, sticky="ew", ipady=4,
                        padx=(8, 0))

        def pick_logs_dir():
            directory = filedialog.askdirectory()
            if directory:
                custom_logs_var.set(directory)

        logs_browse = MirrorButton(frame, t("btn_browse"), pick_logs_dir,
                                    tip=t("tip_logs_dir"))
        storage_var.trace_add("write", _toggle_custom_logs)
        _toggle_custom_logs()

        tk.Label(frame, text=t("settings_theme"), font=F_SUB, bg=Colors.BG,
                 fg=Colors.ACCENT_2, anchor="w").grid(
            row=4, column=0, sticky="w", pady=(12, 4))

        theme_items = list(THEMES.keys())
        theme_display = [t(THEME_TRANS_KEY[n]) for n in theme_items]
        current_theme = str(cfg.get("theme") or "Чёрное зеркало")
        if current_theme not in THEMES:
            current_theme = "Чёрное зеркало"
        theme_var = tk.StringVar(value=t(THEME_TRANS_KEY[current_theme]))
        theme_menu = tk.OptionMenu(frame, theme_var, *theme_display)
        theme_menu.configure(bg=Colors.PANEL_2, fg=Colors.TEXT,
                            activebackground=Colors.PANEL_3,
                            activeforeground=Colors.TEXT,
                            highlightthickness=1,
                            highlightbackground=Colors.BORDER,
                            highlightcolor=Colors.ACCENT,
                            font=F_SUB, bd=0)
        theme_menu["menu"].configure(bg=Colors.PANEL_2, fg=Colors.TEXT,
                                     activebackground=Colors.ACCENT,
                                     activeforeground=Colors.BG)
        theme_menu.grid(row=5, column=0, sticky="w")

        tk.Label(frame, text=t("settings_language"), font=F_SUB, bg=Colors.BG,
                 fg=Colors.ACCENT_2, anchor="w").grid(
            row=6, column=0, sticky="w", pady=(12, 4))

        lang_display = [NATIVE_NAMES[code] for code in LANG_CODES]
        lang_var = tk.StringVar(value=NATIVE_NAMES[get_language()])
        lang_menu = tk.OptionMenu(frame, lang_var, *lang_display)
        lang_menu.configure(bg=Colors.PANEL_2, fg=Colors.TEXT,
                           activebackground=Colors.PANEL_3,
                           activeforeground=Colors.TEXT,
                           highlightthickness=1,
                           highlightbackground=Colors.BORDER,
                           highlightcolor=Colors.ACCENT,
                           font=F_SUB, bd=0)
        lang_menu["menu"].configure(bg=Colors.PANEL_2, fg=Colors.TEXT,
                                    activebackground=Colors.ACCENT,
                                    activeforeground=Colors.BG)
        lang_menu.grid(row=7, column=0, sticky="w")

        tk.Label(frame, text=t("settings_depth"), font=F_SUB, bg=Colors.BG,
                 fg=Colors.ACCENT_2, anchor="w").grid(
            row=8, column=0, sticky="w", pady=(12, 4))

        depth_var = tk.StringVar(value=str(cfg.get("max_history", 100)))
        depth_spin = tk.Spinbox(frame, from_=1, to=1000000, increment=1,
                                textvariable=depth_var, font=F_MONO,
                                width=10, bg=Colors.PANEL_2, fg=Colors.TEXT,
                                insertbackground=Colors.ACCENT,
                                relief="flat", highlightthickness=1,
                                highlightbackground=Colors.BORDER,
                                highlightcolor=Colors.ACCENT,
                                buttonbackground=Colors.PANEL_3)
        depth_spin.grid(row=9, column=0, sticky="w", ipady=4)

        tk.Label(frame, text=t("settings_depth_hint"), font=F_SUB,
                 bg=Colors.BG, fg=Colors.TEXT_DIM, anchor="w",
                 justify=tk.LEFT).grid(row=10, column=0, columnspan=2,
                                      sticky="w", pady=(4, 0))

        tk.Label(frame, text=t("settings_note"),
                 font=F_SUB, bg=Colors.BG, fg=Colors.TEXT_DIM,
                 anchor="w", justify=tk.LEFT).grid(
            row=11, column=0, columnspan=2, sticky="w", pady=(10, 0))

        btns = tk.Frame(win, bg=Colors.BG)
        btns.pack(fill=tk.X, padx=18, pady=(0, 14))

        def save():
            storage_choice = storage_var.get()
            if storage_choice == t("storage_next_to_binary"):
                cfg["log_directory"] = "@app"
            elif storage_choice == t("storage_custom"):
                custom = custom_logs_var.get().strip()
                cfg["log_directory"] = custom or "@app"
            else:
                cfg["log_directory"] = "monitor_logs"
            display_to_internal = {t(THEME_TRANS_KEY[n]): n
                                   for n in THEMES.keys()}
            theme_name = display_to_internal.get(theme_var.get(),
                                                 "Чёрное зеркало")
            cfg["theme"] = theme_name
            code_to_native = {NATIVE_NAMES[c]: c for c in LANG_CODES}
            lang_code = code_to_native.get(lang_var.get(), "ru")
            cfg["language"] = lang_code
            try:
                depth = max(1, int(depth_var.get().strip()))
            except ValueError:
                messagebox.showerror(t("err_title"), t("err_depth_invalid"))
                return
            cfg["max_history"] = depth
            try:
                self._save_config(cfg)
            except OSError as exc:
                messagebox.showerror(t("err_title"),
                                     t("err_save_config", error=exc))
                return
            self._refresh_dirs_window()
            theme_changed = theme_name != Colors.THEME_NAME
            lang_changed = lang_code != get_language()
            win.destroy()
            if theme_changed:
                apply_theme(theme_name)
            if lang_changed:
                set_language(lang_code)
            if theme_changed or lang_changed:
                self._rebuild_ui()
            note = t("settings_saved")
            if theme_changed:
                note += t("status_theme_saved",
                          name=t(THEME_TRANS_KEY[theme_name]))
            if lang_changed:
                note += t("status_lang_saved",
                          name=NATIVE_NAMES[lang_code])
            depth_removed = 0
            if self.monitor is not None:
                self.monitor.max_history = depth
                depth_removed = self.monitor.prune_history()
            if depth_removed:
                note += " · " + t("status_pruned", n=depth_removed)
                self._render_history(note=t("status_pruned", n=depth_removed))
            self.status.set(note)
            self._log("⚙ " + note, "added")

        MirrorButton(btns, t("btn_save"), save, tip=t("tip_save")
                     ).pack(side=tk.LEFT)
        MirrorButton(btns, t("btn_cancel"), win.destroy, tip=t("tip_cancel")
                     ).pack(side=tk.LEFT, padx=(8, 0))

    def get_monitor_instance(self):
        directory_path = self.directory_var.get().strip()
        if not directory_path:
            messagebox.showerror(t("err_title"), t("err_no_dir"))
            self.status.set(t("err_no_dir_status"))
            return None
        try:
            from file_monitor import DirectoryMonitor
            self.monitor = DirectoryMonitor(directory_path)
            return self.monitor
        except Exception as e:
            messagebox.showerror(t("err_title"), t("err_create_monitor",
                                                   error=e))
            self.status.set(f"{t('status_error')} · {e}")
            return None

    def save_state_thread(self):
        def progress_cb(percent):
            # throttle: only update the status text when percent changes
            self._scan_percent = percent
            self._thread_status(t("status_scanning", percent=percent))
            self.root.after(0, lambda p=percent:
                           self.status.set_progress(p))

        def run():
            try:
                directory = self.directory_var.get().strip()
                self._thread_status(t("status_scanning", percent=0))
                self.root.after(0, lambda: self.status.set_progress(0))
                self.root.after(0, self._start_scan_animation)
                monitor = self.get_monitor_instance()
                if not monitor:
                    self._thread_status(self._status_default)
                    self.root.after(0, lambda: self.status.set_progress(None))
                    self.root.after(0, self._stop_scan_animation)
                    return
                log_file = monitor.save_state(progress=progress_cb)
                self._thread_status(t("status_saved",
                                      name=Path(log_file).name))
                self.root.after(0, lambda: self.status.set_progress(None))
                self.root.after(0, self._stop_scan_animation)
                self._thread_ui(lambda: (self._render_history(
                    note=t("note_snapshot_added")),
                    self._remember_last_directory(directory)))
            except Exception as e:
                self.root.after(0, lambda: self.status.set_progress(None))
                self.root.after(0, self._stop_scan_animation)
                messagebox.showerror(t("err_title"),
                                     t("err_save_state", error=e))
                self._thread_status(t("status_error"))

        threading.Thread(target=run, daemon=True).start()

    def compare_with_previous(self):
        """Open the snapshot picker: choose which saved scan to compare with."""
        monitor = self.get_monitor_instance()
        if not monitor:
            return

        log_files = monitor.get_log_files()  # oldest first
        if not log_files:
            messagebox.showinfo(t("info_compare"), t("no_snapshots"))
            return

        self._open_snapshot_picker(monitor, list(reversed(log_files)))

    @staticmethod
    def _snapshot_label(log_file):
        """Human-readable timestamp for a state_*.json file name."""
        name = log_file.stem
        if name.startswith("state_"):
            name = name[len("state_"):]
        return name.replace("_", " ")

    def _open_snapshot_picker(self, monitor, log_files_newest_first):
        """Dark modal window listing every saved scan; newest highlighted."""
        win = tk.Toplevel(self.root)
        win.title(t("picker_title"))
        win.configure(bg=Colors.BG)
        win.transient(self.root)
        win.grab_set()

        w, h = 560, 430
        self.root.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - w) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - h) // 2
        win.geometry(f"{w}x{h}+{max(x, 0)}+{max(y, 0)}")
        win.minsize(420, 320)

        tk.Label(win, text=t("picker_heading"),
                 font=F_BUTTON, bg=Colors.BG, fg=Colors.ACCENT,
                 anchor="w").pack(fill=tk.X, padx=16, pady=(14, 6))
        tk.Label(win, text=t("picker_hint"),
                 font=F_STATUS, bg=Colors.BG, fg=Colors.TEXT_DIM,
                 anchor="w").pack(fill=tk.X, padx=16, pady=(0, 8))

        frame = tk.Frame(win, bg=Colors.PANEL, highlightthickness=1,
                         highlightbackground=Colors.BORDER)
        frame.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 10))

        listbox = tk.Listbox(frame, bg=Colors.PANEL_2, fg=Colors.TEXT_DIM,
                             selectbackground=Colors.ACCENT,
                             selectforeground=Colors.BG,
                             selectborderwidth=0,
                             font=F_MONO, bd=0, highlightthickness=0,
                             activestyle="none", exportselection=False)
        scroll = ttk.Scrollbar(frame, orient=tk.VERTICAL,
                               command=listbox.yview)
        listbox.configure(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True,
                     padx=(6, 0), pady=6)

        for i, log_file in enumerate(log_files_newest_first):
            suffix = t("picker_latest") if i == 0 else ""
            listbox.insert(tk.END,
                           f"  {self._snapshot_label(log_file)}{suffix}")
        # highlight the newest scan by pre-selecting it
        listbox.selection_set(0)
        listbox.focus_set()

        def on_compare(_event=None):
            sel = listbox.curselection()
            index = sel[0] if sel else 0
            snapshot = log_files_newest_first[index]
            win.destroy()
            self._compare_against(monitor, snapshot)

        listbox.bind("<Double-Button-1>", on_compare)
        listbox.bind("<Return>", on_compare)

        btns = tk.Frame(win, bg=Colors.BG)
        btns.pack(fill=tk.X, padx=16, pady=(0, 14))
        MirrorButton(btns, t("btn_compare"), on_compare,
                     tip=t("tip_compare")).pack(side=tk.LEFT)
        MirrorButton(btns, t("btn_cancel"), win.destroy, tip=t("tip_cancel")
                     ).pack(side=tk.LEFT, padx=(8, 0))

    def _compare_against(self, monitor, snapshot_path):
        """Scan the directory in background and diff it against a snapshot."""
        def progress_cb(percent):
            self._scan_percent = percent
            self._thread_status(t("status_scanning", percent=percent))
            self.root.after(0, lambda p=percent:
                           self.status.set_progress(p))

        def run():
            try:
                self._thread_status(t("status_scanning", percent=0))
                self.root.after(0, lambda: self.status.set_progress(0))
                self.root.after(0, self._start_scan_animation)
                current_state = monitor.get_directory_state(
                    progress=progress_cb)
                old_state = monitor.load_state(snapshot_path)
                differences = monitor.compare_states(old_state, current_state)
                # the current scan also becomes a new history snapshot
                saved_file = monitor.save_state_object(current_state)
                saved_name = Path(saved_file).name
            except Exception as e:
                self.root.after(0, lambda: self.status.set_progress(None))
                self.root.after(0, self._stop_scan_animation)
                messagebox.showerror(t("err_title"),
                                     t("err_compare", error=e))
                self._thread_status(t("status_error"))
                return
            self.root.after(0, lambda: self.status.set_progress(None))
            self.root.after(0, self._stop_scan_animation)
            label = self._snapshot_label(snapshot_path)
            self._thread_ui(lambda: self._show_comparison(
                differences, label, saved_name))

        threading.Thread(target=run, daemon=True).start()

    def _show_comparison(self, differences, source_name=None,
                          saved_name=None):
        """Render comparison results in the results panel (main thread)."""
        self._clear()
        self._banner(t("cmp_banner"))

        if differences is None:
            self._log(t("cmp_no_history"), "dim")
            self.status.set(t("cmp_status_none"))
            return

        labels = {"added": t("cmp_added"), "removed": t("cmp_removed"),
                  "modified": t("cmp_modified")}
        counts = []
        for key, tag in (("added", "added"),
                         ("removed", "removed"),
                         ("modified", "modified")):
            items = differences.get(key) or []
            counts.append(f"{len(items)} {labels[key]}")
            if items:
                self._log(f"{labels[key].upper()} ({len(items)}):", tag)
                for file_path in items:
                    self._log(f"  · {file_path}", tag)
                self._log("")

        if not any(differences.get(k) for k in
                   ("added", "removed", "modified")):
            self._log(t("cmp_no_changes"), "dim")

        if saved_name:
            self._log("")
            self._log(t("cmp_saved", name=saved_name), "added")

        suffix = t("cmp_with", source=source_name) if source_name else ""
        self.status.set(t("cmp_status", counts=" / ".join(counts)) + suffix)

    # ------------------------------------------------------------ directories
    def open_dirs_window(self):
        """Window listing every directory ever scanned, with actions."""
        from file_monitor import get_scanned_directories

        win = tk.Toplevel(self.root)
        win.title(t("dirs_title"))
        win.configure(bg=Colors.BG)
        win.transient(self.root)
        win.geometry("900x460")
        win.minsize(640, 320)

        tk.Label(win, text=t("dirs_title"), font=F_BUTTON, bg=Colors.BG,
                 fg=Colors.ACCENT, anchor="w").pack(fill=tk.X,
                                                    padx=16, pady=(14, 2))
        tk.Label(win, text=t("dirs_legend"), font=F_STATUS, bg=Colors.BG,
                 fg=Colors.TEXT_DIM, anchor="w").pack(fill=tk.X,
                                                      padx=16, pady=(0, 8))

        outer = tk.Frame(win, bg=Colors.PANEL, highlightthickness=1,
                         highlightbackground=Colors.BORDER)
        outer.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 14))

        canvas = tk.Canvas(outer, bg=Colors.PANEL, highlightthickness=0,
                           bd=0)
        scrollbar = ttk.Scrollbar(outer, orient="vertical",
                                  command=canvas.yview)
        rows = tk.Frame(canvas, bg=Colors.PANEL)
        rows.bind("<Configure>",
                  lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        win_id = canvas.create_window((0, 0), window=rows, anchor="nw")
        canvas.bind("<Configure>",
                    lambda e: canvas.itemconfigure(win_id, width=e.width))
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.bind("<MouseWheel>",
                    lambda e: canvas.yviewscroll(int(-e.delta / 120),
                                                 "units"))

        def refresh():
            for child in rows.winfo_children():
                child.destroy()
            entries = get_scanned_directories()
            if not entries:
                tk.Label(rows, text=t("dirs_empty"), font=F_SUB,
                         bg=Colors.PANEL, fg=Colors.TEXT_DIM,
                         anchor="w").pack(fill=tk.X, padx=12, pady=12)
            else:
                for entry in entries:
                    self._render_dir_row(rows, entry, refresh)

        refresh()
        self._dirs_window = win
        self._dirs_refresh = refresh

    def _storage_description(self):
        """Where scan snapshots are stored, per the current config."""
        from file_monitor import _read_config_file
        raw = str(_read_config_file().get("log_directory", "")).strip()
        if raw.lower() == "@app":
            return t("storage_where_beside")
        if not raw:
            return t("storage_where_beside")
        if Path(raw).is_absolute():
            return raw
        return t("storage_where_in")

    def _refresh_dirs_window(self):
        """Update the directories window if it is open."""
        win = getattr(self, "_dirs_window", None)
        if win is not None and win.winfo_exists():
            self._dirs_refresh()

    def _render_dir_row(self, parent, entry, refresh):
        """One line in the directories window: info + three actions."""
        path = entry["path"]
        last = self._format_scan_time(entry.get("last_scan", ""))
        line = t("dirs_line", path=path, scans=entry["scans"],
                 files=entry["files"],
                 size=self._human_size(entry["bytes"]), last=last,
                 storage=self._storage_description())

        row = tk.Frame(parent, bg=Colors.PANEL_2, highlightthickness=1,
                       highlightbackground=Colors.BORDER)
        row.pack(fill=tk.X, padx=8, pady=4)

        info = tk.Label(row, text=line, font=F_MONO_SM, bg=Colors.PANEL_2,
                        fg=Colors.TEXT, anchor="w", justify=tk.LEFT,
                        wraplength=640)
        info.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 6),
                  pady=6)
        self._make_clickable(info, path)

        actions = tk.Frame(row, bg=Colors.PANEL_2)
        actions.pack(side=tk.RIGHT, padx=(0, 8), pady=4)
        self._dir_action_button(actions, "📂", self._open_in_explorer,
                                 path, t("tip_open_explorer")
                                 ).pack(side=tk.LEFT, padx=(0, 4))
        self._dir_action_button(actions, "✎", self._change_dir_path,
                                 path, t("tip_change_path")
                                 ).pack(side=tk.LEFT, padx=(0, 4))
        self._dir_action_button(actions, "🗑", self._remove_dir_entry,
                                 path, t("tip_remove_dir")
                                 ).pack(side=tk.LEFT)

    def _make_clickable(self, widget, path):
        """Make a widget behave like a clickable directory link."""
        try:
            widget.configure(cursor="hand2")
        except tk.TclError:
            pass
        widget.bind("<Button-1>",
                    lambda _e, p=path: self._select_directory(p))
        widget.bind("<Enter>",
                    lambda _e, w=widget: w.configure(fg=Colors.ACCENT))
        widget.bind("<Leave>",
                    lambda _e, w=widget: w.configure(fg=Colors.TEXT))

    def _select_directory(self, path):
        """Load the chosen directory as if it were picked via browse."""
        path = str(path)
        self.directory_var.set(path)
        self.status.set(t("status_directory", path=path))
        win = getattr(self, "_dirs_window", None)
        if win is not None:
            win.destroy()
        self._dirs_window = None
        self._dirs_refresh = None
        self._autoload_history()

    def _dir_action_button(self, parent, text, command, path, tip=None):
        """Compact icon button for the directories window."""
        btn = MirrorButton(parent, text, lambda: command(path), tip=tip)
        btn.configure(padx=8, pady=4, font=F_MONO_SM)
        return btn

    @staticmethod
    def _human_size(num_bytes):
        """Human-readable file size (КБ/МБ/ГБ)."""
        try:
            size = float(num_bytes)
        except (TypeError, ValueError):
            return "0 Б"
        for unit in ("Б", "КБ", "МБ", "ГБ", "ТБ"):
            if size < 1024 or unit == "ТБ":
                if unit == "Б":
                    return f"{int(size)} Б"
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} ТБ"

    @staticmethod
    def _format_scan_time(iso_text):
        """Short readable timestamp for the registry line."""
        if not iso_text:
            return "—"
        try:
            stamp = datetime.datetime.fromisoformat(iso_text)
            return stamp.strftime("%Y-%m-%d %H:%M")
        except ValueError:
            return str(iso_text)

    @staticmethod
    def _open_in_explorer(path):
        """Open a folder in the system file manager."""
        folder = Path(path)
        if not folder.is_dir():
            messagebox.showerror(t("err_title"),
                                 t("err_open_dir", error=str(folder)))
            return
        try:
            if sys.platform == "win32":
                os.startfile(str(folder))  # noqa: S606
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(folder)])
            else:
                subprocess.Popen(["xdg-open", str(folder)])
        except OSError as e:
            messagebox.showerror(t("err_title"),
                                 t("err_open_dir", error=e))

    def _change_dir_path(self, old_path):
        """Update a registry entry with a new location."""
        from file_monitor import (rename_scanned_directory, log_dir_for)
        new_path = filedialog.askdirectory()
        if not new_path:
            return
        # best-effort: переносим папку снимков на новое место
        try:
            old_logs = log_dir_for(old_path)
            new_logs = log_dir_for(new_path)
            if old_logs != new_logs and old_logs.is_dir():
                new_logs.parent.mkdir(parents=True, exist_ok=True)
                if not new_logs.exists():
                    old_logs.rename(new_logs)
        except OSError:
            pass
        rename_scanned_directory(old_path, new_path)
        # если это текущий каталог — обновляем поле ввода
        current = self.directory_var.get().strip()
        try:
            if current and Path(current).resolve() == Path(old_path).resolve():
                self.directory_var.set(new_path)
        except OSError:
            pass
        self.status.set(t("status_dir_renamed"))
        self._refresh_dirs_window()

    def _remove_dir_entry(self, path):
        """Forget a directory from the registry."""
        from file_monitor import (unregister_scanned_directory,
                                 log_dir_for)
        if not messagebox.askyesno(t("dirs_title"),
                                   t("confirm_remove_dir", path=path)):
            return
        logs = log_dir_for(path)
        delete_logs = False
        if logs.is_dir():
            delete_logs = messagebox.askyesno(t("dirs_title"),
                                             t("confirm_remove_scans"))
        unregister_scanned_directory(path)
        if delete_logs:
            shutil.rmtree(logs, ignore_errors=True)
        self.status.set(t("status_dir_removed"))
        self._refresh_dirs_window()

    def view_history(self):
        """Show the list of saved scans in the results panel."""
        if self.get_monitor_instance():
            self._render_history()

    def _render_history(self, note=None):
        """Render the clickable history of saved scans in the results panel."""
        try:
            monitor = self.get_monitor_instance()
            if not monitor:
                return

            log_files = monitor.get_log_files()
            self._clear()
            self._banner(t("hist_banner"))

            if note:
                self._log(note, "added")
                self._log("")

            if not log_files:
                self._log(t("hist_empty"), "dim")
                self.status.set(t("hist_status_empty"))
                return

            for i, log_file in enumerate(reversed(log_files)):
                timestamp = (log_file.name
                             .replace("state_", "")
                             .replace(".json", ""))
                self._register_history_entry(log_file, timestamp, i)

            self._log("")
            self._log(t("hist_hint"), "dim")
            self.status.set(t("hist_status_count", count=len(log_files)))
        except Exception as e:
            messagebox.showerror(t("err_title"), t("err_history", error=e))

    def _register_history_entry(self, log_file, timestamp, index):
        """Make one history line clickable (opens the snapshot viewer)."""
        tag = f"hist_{index}"
        self.output_text.tag_configure(tag, foreground=Colors.ACCENT,
                                       underline=True)
        self.output_text.tag_bind(
            tag, "<Button-1>",
            lambda event, lf=log_file: self.open_snapshot(lf))
        self.output_text.tag_bind(
            tag, "<Enter>",
            lambda event, t=tag: self._history_hover_on(t))
        self.output_text.tag_bind(
            tag, "<Leave>",
            lambda event, t=tag: self._history_hover_off(t))
        self._log(f"  ◈ {timestamp}   [{log_file.name}]", tag)

    def _history_hover_on(self, tag):
        """Hover feedback for a clickable history line: color + hand cursor."""
        self.output_text.tag_configure(tag, foreground=Colors.TEXT)
        self.output_text.configure(cursor="hand2")

    def _history_hover_off(self, tag):
        self.output_text.tag_configure(tag, foreground=Colors.ACCENT)
        self.output_text.configure(cursor="xterm")

    def open_snapshot(self, log_file):
        """Open a window with the contents of a snapshot."""
        try:
            monitor = self.get_monitor_instance()
            if not monitor:
                return

            log_files = monitor.get_log_files()
            idx = log_files.index(Path(log_file))
            state = monitor.load_state(log_file)

            prev_state = None
            if idx > 0:
                prev_state = monitor.load_state(log_files[idx - 1])
            diff = None
            if prev_state is not None:
                diff = monitor.compare_states(prev_state, state)

            files = state.get("files", {})
            total_size = sum(info["size"] for info in files.values())
            timestamp = (log_file.name
                         .replace("state_", "")
                         .replace(".json", ""))

            top = tk.Toplevel(self.root)
            top.title(t("snapshot_title", name=log_file.name))
            top.geometry("860x560")
            top.minsize(640, 400)
            top.configure(bg=Colors.BG)
            top.transient(self.root)

            GradientHeader(
                top,
                t("snapshot_banner", timestamp=timestamp),
                t("snapshot_files_total", count=len(files),
                  size=self._fmt_size(total_size)),
            ).pack(fill=tk.X)

            body = tk.Frame(top, bg=Colors.BG)
            body.pack(fill=tk.BOTH, expand=True, padx=12, pady=(10, 12))
            body.columnconfigure(0, weight=1)
            body.rowconfigure(0, weight=1)

            txt = tk.Text(body, wrap=tk.WORD, font=F_MONO, height=12,
                          bg=Colors.PANEL, fg=Colors.TEXT,
                          relief="flat", bd=0, highlightthickness=0,
                          padx=14, pady=10)
            scroll = ttk.Scrollbar(body, orient=tk.VERTICAL,
                                   command=txt.yview)
            txt.configure(yscrollcommand=scroll.set)
            txt.grid(row=0, column=0, sticky="nsew")
            scroll.grid(row=0, column=1, sticky="ns", padx=(2, 0))

            txt.tag_configure("header", foreground=Colors.ACCENT,
                              font=("Cascadia Code", 10, "bold"))
            txt.tag_configure("added", foreground=Colors.GREEN)
            txt.tag_configure("removed", foreground=Colors.RED)
            txt.tag_configure("modified", foreground=Colors.ORANGE)
            txt.tag_configure("dim", foreground=Colors.TEXT_DIM)

            def w(line, tag=None):
                txt.insert(tk.END, line + "\n", tag)

            w("═" * 64, "header")
            w(f"  {t('snapshot_line', timestamp=timestamp)}", "header")
            w(f"  {t('snapshot_files_line', count=len(files), size=self._fmt_size(total_size))}",
              "header")
            if diff is not None:
                w(f"  {t('snapshot_diff', added=len(diff['added']), removed=len(diff['removed']), modified=len(diff['modified']))}",
                  "header")
            w("═" * 64, "header")
            w("")

            added = set(diff["added"]) if diff else set()
            removed = set(diff["removed"]) if diff else set()
            modified = set(diff["modified"]) if diff else set()

            if removed:
                w(t("sec_removed", count=len(removed)), "removed")
                for path in sorted(removed):
                    info = prev_state["files"].get(path, {})
                    w(f"  · {path}  ({self._fmt_size(info.get('size', 0))})  "
                      f"[{self._short_hash(info.get('hash'))}]", "removed")
                w("")

            if added:
                w(t("sec_added", count=len(added)), "added")
                for path in sorted(added):
                    info = files[path]
                    w(f"  · {path}  ({self._fmt_size(info['size'])})  "
                      f"[{self._short_hash(info.get('hash'))}]", "added")
                w("")

            if modified:
                w(t("sec_modified", count=len(modified)), "modified")
                for path in sorted(modified):
                    info = files[path]
                    w(f"  · {path}  ({self._fmt_size(info['size'])})  "
                      f"[{self._short_hash(info.get('hash'))}]", "modified")
                w("")

            stable = sorted(p for p in files if p not in added | modified)
            if stable:
                w(t("sec_stable", count=len(stable)), "dim")
                for path in stable:
                    info = files[path]
                    w(f"  · {path}  ({self._fmt_size(info['size'])})", "dim")
                w("")

            if not any((added, removed, modified, stable)):
                w(t("snapshot_empty"), "dim")

            txt.configure(state=tk.DISABLED)
            self.status.set(t("snapshot_status", timestamp=timestamp,
                              count=len(files)))
        except Exception as e:
            messagebox.showerror(t("err_title"),
                                 t("err_open_snapshot", error=e))

    @staticmethod
    def _short_hash(digest, length=16):
        """Shorten a SHA-256 hex digest for display."""
        if not digest:
            return "—"
        return digest[:length] + "…"

    @staticmethod
    def _fmt_size(size_bytes):
        """Human-readable file size."""
        size = float(size_bytes)
        units = (t("unit_b"), t("unit_kb"), t("unit_mb"), t("unit_gb"))
        last = len(units) - 1
        for i, unit in enumerate(units):
            if size < 1024 or i == last:
                return f"{size:.0f} {unit}" if i == 0 \
                    else f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} {units[-1]}"

    def generate_report(self):
        directory_path = self.directory_var.get().strip()
        if not directory_path:
            messagebox.showerror(t("err_title"), t("err_no_dir"))
            self.status.set(t("err_no_dir_status"))
            return
        self._thread_status(t("status_report_building"))

        def run():
            try:
                from generate_report import build_report
                from file_monitor import DirectoryMonitor

                report = build_report(directory_path)

                if report["snapshots"] == 0:
                    self._thread_ui(lambda: (
                        self._clear(),
                        self._banner(t("report_banner")),
                        self._log(t("report_no_history"), "dim")))
                    self._thread_status(t("report_status_none"))
                    return

                # Save the plain-text report next to the snapshots
                monitor = DirectoryMonitor(directory_path)
                report_file = (monitor.log_directory /
                               f"report_{datetime.datetime.now():%Y-%m-%d_%H-%M-%S}.txt")
                text = self._format_report_text(report)
                report_file.write_text(text, encoding="utf-8")

                self._thread_ui(lambda: self._render_report(report))
                self._thread_status(t("report_status",
                                      count=report["snapshots"],
                                      file=report_file.name))
            except Exception as e:
                messagebox.showerror(t("err_title"),
                                     t("err_report", error=e))
                self._thread_status(t("status_error"))

        threading.Thread(target=run, daemon=True).start()

    @staticmethod
    def _format_report_text(report):
        """Plain-text version of the report (also saved to file)."""
        lines = [
            t("report_file_title"),
            "=" * 50,
            t("report_file_directory", directory=report["directory"]),
            t("report_file_snapshots", count=report["snapshots"]),
            "",
        ]
        if report["timeline"]:
            for entry in report["timeline"]:
                hashes = entry.get("hashes", {})
                lines.append(t("report_file_changes_at",
                              timestamp=entry["timestamp"],
                              file=entry["log_file"]))
                for label, items in ((t("report_file_added"), entry["added"]),
                                     (t("report_file_removed"),
                                      entry["removed"]),
                                     (t("report_file_modified"),
                                      entry["modified"])):
                    if items:
                        lines.append(f"  {t('report_file_count', label=label, count=len(items))}")
                        for path in items:
                            lines.append(f"    - {path}  "
                                         f"[{hashes.get(path, '—')}]")
                if not any((entry["added"], entry["removed"],
                            entry["modified"])):
                    lines.append(f"  {t('report_file_no_changes')}")
                lines.append("")
        else:
            lines.append(t("report_file_no_data"))
            lines.append("")
        avg_str = f"{report['avg_files']:.1f}"
        lines.append(t("report_file_total"))
        lines.append(f"  {t('report_file_unique', count=report['unique_files'])}")
        lines.append(f"  {t('report_file_avg', avg=avg_str)}")
        return "\n".join(lines)

    def _render_report(self, report):
        """Show the report in the output panel with color coding."""
        self._clear()
        self._banner(t("report_banner"))
        self._log(t("report_file_directory", directory=report["directory"]),
                  "dim")
        self._log(t("report_summary", snapshots=report["snapshots"],
                    unique=report["unique_files"],
                    avg=f"{report['avg_files']:.1f}"), "dim")
        self._log("")

        if not report["timeline"]:
            self._log(t("report_file_no_data"), "dim")
            return

        for entry in report["timeline"]:
            hashes = entry.get("hashes", {})
            self._log(f"◈ {entry['timestamp']}  ({entry['log_file']})",
                      "header")
            sections = ((t("report_file_added"), "added", entry["added"]),
                        (t("report_file_removed"), "removed",
                         entry["removed"]),
                        (t("report_file_modified"), "modified",
                         entry["modified"]))
            for label, tag, items in sections:
                if items:
                    self._log(f"  {label} ({len(items)}) · SHA-256:", tag)
                    for file_path in items:
                        digest = hashes.get(file_path)
                        short = (digest[:16] + "…") if digest else "—"
                        self._log(f"    · {file_path}  [{short}]", tag)
            if not any((entry["added"], entry["removed"],
                        entry["modified"])):
                self._log(f"  {t('report_file_no_changes')}", "dim")
            self._log("")

        self._log(t("report_total_line", unique=report["unique_files"],
                    avg=f"{report['avg_files']:.1f}"), "header")

    # ------------------------------------------------------------------ thread utils
    def _thread_status(self, text):
        self.root.after(0, lambda: self.status.set(text))

    def _thread_ui(self, func):
        self.root.after(0, func)


def main():
    root = tk.Tk()
    app = DirectoryMonitorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
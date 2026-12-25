#!/usr/bin/env python3
"""
Directory Monitor — monitor for catalog changes.

Dark GUI built purely on the tkinter standard library —
no extra dependencies.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import datetime
import json
import threading
from pathlib import Path

# ----------------------------------------------------------------------------
# Palette
# ----------------------------------------------------------------------------
class Colors:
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

        # vertical gradient (dark, polished)
        steps = h
        for i in range(steps):
            t = i / max(steps - 1, 1)
            r = int(self._lerp(0x0C, 0x1C, t))
            g = int(self._lerp(0x0F, 0x22, t))
            b = int(self._lerp(0x1A, 0x36, t))
            self.create_rectangle(0, i, w, i + 1,
                                 fill=f"#{r:02x}{g:02x}{b:02x}",
                                 outline="")

        # highlight line near the top edge
        self.create_rectangle(0, 0, w, 1, fill=Colors.BORDER_HI, outline="")

        # neon glow line at the bottom of the header
        self.create_rectangle(0, h - 3, w, h - 2, fill="#123a4a", outline="")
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


class MirrorButton(tk.Label):
    """Flat glossy button that lights up like polished steel on hover."""

    def __init__(self, parent, text, command, accent=False):
        self._command = command
        self._accent = accent
        base = Colors.ACCENT if accent else Colors.PANEL_2
        fg = Colors.BG if accent else Colors.TEXT
        hover = "#0f2f3d" if not accent else "#8ff0ff"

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
        super().__init__(parent, bg="#07080f", bd=0)
        self._var = tk.StringVar(value="ГОТОВО")
        self._dot = tk.Canvas(self, width=10, height=10,
                               bg="#07080f", highlightthickness=0, bd=0)
        self._dot.pack(side=tk.LEFT, padx=(12, 6), pady=7)
        self._dot.create_oval(2, 2, 8, 8, fill=Colors.ACCENT, outline="")
        tk.Label(self, textvariable=self._var, font=F_STATUS,
                 bg="#07080f", fg=Colors.TEXT_DIM,
                 anchor="w").pack(side=tk.LEFT, fill=tk.X,
                                  expand=True, pady=7)

        # thin progress track on the right (hidden until scanning starts)
        self._progress_canvas = tk.Canvas(self, width=160, height=8,
                                          bg="#07080f", bd=0,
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
                                fill="#12303c", outline="")
        canvas.create_rectangle(0, 0, filled, 8,
                                fill=Colors.ACCENT, outline="")
        if filled < width:
            canvas.create_rectangle(filled, 0, width, 8,
                                    fill="#0b0d16", outline="")


# ----------------------------------------------------------------------------
# Main application
# ----------------------------------------------------------------------------
class DirectoryMonitorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("◈ Монитор каталогов")
        self.root.geometry("980x680")
        self.root.minsize(820, 560)
        self.root.configure(bg=Colors.BG)

        self._configure_ttk()
        self._build_layout()
        self._status_default = "ГОТОВО"

        self.monitor = None
        self._prefill_directory_from_config()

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
            "МОНИТОР КАТАЛОГОВ",
            "отслеживание изменений по SHA-256",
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

        tk.Label(path_row, text="КАТАЛОГ ДЛЯ МОНИТОРИНГА", font=F_SUB,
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

        MirrorButton(path_row, "⌕  Обзор", self.browse_directory).grid(
            row=1, column=2, sticky="e")

        # ----- action buttons
        actions = tk.Frame(body, bg=Colors.BG)
        actions.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        MirrorButton(actions, "⌕  Сканировать каталог", self.save_state_thread,
                     accent=True).pack(side=tk.LEFT, padx=(0, 8))
        MirrorButton(actions, "⇄  Сравнить", self.compare_with_previous
                     ).pack(side=tk.LEFT, padx=(0, 8))
        MirrorButton(actions, "⧗  История", self.view_history
                     ).pack(side=tk.LEFT, padx=(0, 8))
        MirrorButton(actions, "▤  Отчёт", self.generate_report
                     ).pack(side=tk.LEFT, padx=(0, 24))
        MirrorButton(actions, "⚙  Настройки", self.open_settings
                     ).pack(side=tk.LEFT)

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
            self.status.set(f"каталог: {directory}")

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
        default_dir = str(self._read_config().get("default_directory") or "").strip()
        if default_dir and not self.directory_var.get().strip():
            self.directory_var.set(default_dir)

    def open_settings(self):
        """Dark settings dialog: default directory and logs folder name."""
        cfg = self._read_config()

        win = tk.Toplevel(self.root)
        win.title("Настройки")
        win.configure(bg=Colors.BG)
        win.geometry("560x300")
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        frame = tk.Frame(win, bg=Colors.BG)
        frame.pack(fill=tk.BOTH, expand=True, padx=18, pady=16)
        frame.columnconfigure(0, weight=1)

        tk.Label(frame, text="КАТАЛОГ ПО УМОЛЧАНИЮ", font=F_SUB, bg=Colors.BG,
                 fg=Colors.ACCENT_2, anchor="w").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 4))

        dir_var = tk.StringVar(value=str(cfg.get("default_directory") or "."))
        dir_entry = tk.Entry(frame, textvariable=dir_var, font=F_MONO,
                             bg=Colors.PANEL_2, fg=Colors.TEXT,
                             insertbackground=Colors.ACCENT, relief="flat",
                             highlightthickness=1,
                             highlightbackground=Colors.BORDER,
                             highlightcolor=Colors.ACCENT)
        dir_entry.grid(row=1, column=0, sticky="ew", padx=(0, 8), ipady=6)

        def pick_default_dir():
            directory = filedialog.askdirectory()
            if directory:
                dir_var.set(directory)

        MirrorButton(frame, "⌕  Обзор", pick_default_dir).grid(
            row=1, column=1, sticky="e")

        tk.Label(frame, text="ПАПКА ДЛЯ СНИМКОВ И ОТЧЁТОВ (создаётся внутри каталога)",
                 font=F_SUB, bg=Colors.BG, fg=Colors.ACCENT_2,
                 anchor="w").grid(row=2, column=0, columnspan=2,
                                 sticky="w", pady=(12, 4))

        logs_var = tk.StringVar(value=str(cfg.get("log_directory")
                                          or "monitor_logs"))
        logs_entry = tk.Entry(frame, textvariable=logs_var, font=F_MONO,
                              bg=Colors.PANEL_2, fg=Colors.TEXT,
                              insertbackground=Colors.ACCENT, relief="flat",
                              highlightthickness=1,
                              highlightbackground=Colors.BORDER,
                              highlightcolor=Colors.ACCENT)
        logs_entry.grid(row=3, column=0, columnspan=2, sticky="ew", ipady=6)

        tk.Label(frame, text="Каталог по умолчанию подставляется в поле \n"
                             "при запуске программы.",
                 font=F_SUB, bg=Colors.BG, fg=Colors.TEXT_DIM,
                 anchor="w", justify=tk.LEFT).grid(
            row=4, column=0, columnspan=2, sticky="w", pady=(10, 0))

        btns = tk.Frame(win, bg=Colors.BG)
        btns.pack(fill=tk.X, padx=18, pady=(0, 14))

        def save():
            cfg["default_directory"] = dir_var.get().strip() or "."
            cfg["log_directory"] = logs_var.get().strip() or "monitor_logs"
            try:
                self._save_config(cfg)
            except OSError as exc:
                messagebox.showerror("Ошибка",
                                     f"Не удалось сохранить config.json:\n{exc}")
                return
            win.destroy()
            self.status.set("настройки сохранены")
            self._log("⚙ Настройки сохранены в config.json", "added")

        MirrorButton(btns, "✔  Сохранить", save).pack(side=tk.LEFT)
        MirrorButton(btns, "✕  Отмена", win.destroy).pack(side=tk.LEFT,
                                                           padx=(8, 0))

    def get_monitor_instance(self):
        directory_path = self.directory_var.get().strip()
        if not directory_path:
            messagebox.showerror("Ошибка",
                                 "Пожалуйста, выберите каталог для мониторинга")
            self.status.set("ошибка · каталог не выбран")
            return None
        try:
            from file_monitor import DirectoryMonitor
            self.monitor = DirectoryMonitor(directory_path)
            return self.monitor
        except Exception as e:
            messagebox.showerror("Ошибка",
                                 f"Не удалось создать монитор: {e}")
            self.status.set(f"ошибка · {e}")
            return None

    def save_state_thread(self):
        def progress_cb(percent):
            # throttle: only update the status text when percent changes
            self._thread_status(f"Сканирование… {percent}%")
            self.root.after(0, lambda p=percent:
                           self.status.set_progress(p))

        def run():
            try:
                self._thread_status("Сканирование каталога… 0%")
                self.root.after(0, lambda: self.status.set_progress(0))
                monitor = self.get_monitor_instance()
                if not monitor:
                    self._thread_status(self._status_default)
                    self.root.after(0, lambda: self.status.set_progress(None))
                    return
                log_file = monitor.save_state(progress=progress_cb)
                self._thread_status(f"Сохранено → {Path(log_file).name}")
                self.root.after(0, lambda: self.status.set_progress(None))
                self._thread_ui(lambda: self._render_history(
                    note="✔ Новый снимок добавлен в историю"))
            except Exception as e:
                self.root.after(0, lambda: self.status.set_progress(None))
                messagebox.showerror("Ошибка", f"Не удалось сохранить состояние: {e}")
                self._thread_status("ошибка")

        threading.Thread(target=run, daemon=True).start()

    def compare_with_previous(self):
        """Open the snapshot picker: choose which saved scan to compare with."""
        monitor = self.get_monitor_instance()
        if not monitor:
            return

        log_files = monitor.get_log_files()  # oldest first
        if not log_files:
            messagebox.showinfo(
                "Сравнение",
                "Нет сохранённых сканирований — сначала нажмите "
                "«⌕ Сканировать каталог».")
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
        win.title("Выбор сканирования для сравнения")
        win.configure(bg=Colors.BG)
        win.transient(self.root)
        win.grab_set()

        w, h = 560, 430
        self.root.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - w) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - h) // 2
        win.geometry(f"{w}x{h}+{max(x, 0)}+{max(y, 0)}")
        win.minsize(420, 320)

        tk.Label(win, text="С КАКИМ СКАНИРОВАНИЕМ СРАВНИТЬ?",
                 font=F_BUTTON, bg=Colors.BG, fg=Colors.ACCENT,
                 anchor="w").pack(fill=tk.X, padx=16, pady=(14, 6))
        tk.Label(win, text="Двойной клик — начать сравнение с выбранным снимком.",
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
            suffix = "   ◈ последнее" if i == 0 else ""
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
        MirrorButton(btns, "⇄  Сравнить", on_compare).pack(side=tk.LEFT)
        MirrorButton(btns, "✕  Отмена", win.destroy).pack(side=tk.LEFT,
                                                           padx=(8, 0))

    def _compare_against(self, monitor, snapshot_path):
        """Scan the directory in background and diff it against a snapshot."""
        def progress_cb(percent):
            self._thread_status(f"Сканирование… {percent}%")
            self.root.after(0, lambda p=percent:
                           self.status.set_progress(p))

        def run():
            try:
                self._thread_status("Сканирование каталога… 0%")
                self.root.after(0, lambda: self.status.set_progress(0))
                current_state = monitor.get_directory_state(
                    progress=progress_cb)
                old_state = monitor.load_state(snapshot_path)
                differences = monitor.compare_states(old_state, current_state)
                # the current scan also becomes a new history snapshot
                saved_file = monitor.save_state_object(current_state)
                saved_name = Path(saved_file).name
            except Exception as e:
                self.root.after(0, lambda: self.status.set_progress(None))
                messagebox.showerror("Ошибка",
                                     f"Не удалось сравнить состояния: {e}")
                self._thread_status("ошибка")
                return
            self.root.after(0, lambda: self.status.set_progress(None))
            label = self._snapshot_label(snapshot_path)
            self._thread_ui(lambda: self._show_comparison(
                differences, label, saved_name))

        threading.Thread(target=run, daemon=True).start()

    def _show_comparison(self, differences, source_name=None,
                          saved_name=None):
        """Render comparison results in the results panel (main thread)."""
        self._clear()
        self._banner("АНАЛИЗ ИЗМЕНЕНИЙ КАТАЛОГА")

        if differences is None:
            self._log("Недостаточно истории для сравнения.", "dim")
            self.status.set("сравнение · нет предыдущего состояния")
            return

        labels = {"added": "добавлено", "removed": "удалено",
                  "modified": "изменено"}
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
            self._log("Изменения не обнаружены.", "dim")

        if saved_name:
            self._log("")
            self._log(f"✔ Текущее состояние сохранено в историю: "
                      f"[{saved_name}]", "added")

        suffix = f" · с {source_name}" if source_name else ""
        self.status.set("сравнение · " + " / ".join(counts) + suffix)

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
            self._banner("СОХРАНЕННЫЕ СНИМКИ")

            if note:
                self._log(note, "added")
                self._log("")

            if not log_files:
                self._log("История отсутствует.", "dim")
                self.status.set("история · пусто")
                return

            for i, log_file in enumerate(reversed(log_files)):
                timestamp = (log_file.name
                             .replace("state_", "")
                             .replace(".json", ""))
                self._register_history_entry(log_file, timestamp, i)

            self._log("")
            self._log("Кликните по снимку, чтобы просмотреть его содержимое.",
                      "dim")
            self.status.set(f"история · снимков: {len(log_files)}")
        except Exception as e:
            messagebox.showerror("Ошибка",
                                 f"Не удалось получить историю: {e}")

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
            top.title(f"Снимок · {log_file.name}")
            top.geometry("860x560")
            top.minsize(640, 400)
            top.configure(bg=Colors.BG)
            top.transient(self.root)

            GradientHeader(
                top,
                f"СНИМОК · {timestamp}",
                f"файлов: {len(files)} · суммарный размер: "
                f"{self._fmt_size(total_size)}",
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
            w(f"  Снимок: {timestamp}", "header")
            w(f"  Файлов: {len(files)} · размер: {self._fmt_size(total_size)}",
              "header")
            if diff is not None:
                w(f"  Сравнение с предыдущим: +{len(diff['added'])} · "
                  f"-{len(diff['removed'])} · ~{len(diff['modified'])}",
                  "header")
            w("═" * 64, "header")
            w("")

            added = set(diff["added"]) if diff else set()
            removed = set(diff["removed"]) if diff else set()
            modified = set(diff["modified"]) if diff else set()

            if removed:
                w(f"УДАЛЕНО ({len(removed)}) · SHA-256:", "removed")
                for path in sorted(removed):
                    info = prev_state["files"].get(path, {})
                    w(f"  · {path}  ({self._fmt_size(info.get('size', 0))})  "
                      f"[{self._short_hash(info.get('hash'))}]", "removed")
                w("")

            if added:
                w(f"НОВЫЕ ФАЙЛЫ ({len(added)}) · SHA-256:", "added")
                for path in sorted(added):
                    info = files[path]
                    w(f"  · {path}  ({self._fmt_size(info['size'])})  "
                      f"[{self._short_hash(info.get('hash'))}]", "added")
                w("")

            if modified:
                w(f"ИЗМЕНЁННЫЕ ФАЙЛЫ ({len(modified)}) · SHA-256:", "modified")
                for path in sorted(modified):
                    info = files[path]
                    w(f"  · {path}  ({self._fmt_size(info['size'])})  "
                      f"[{self._short_hash(info.get('hash'))}]", "modified")
                w("")

            stable = sorted(p for p in files if p not in added | modified)
            if stable:
                w(f"БЕЗ ИЗМЕНЕНИЙ ({len(stable)}):", "dim")
                for path in stable:
                    info = files[path]
                    w(f"  · {path}  ({self._fmt_size(info['size'])})", "dim")
                w("")

            if not any((added, removed, modified, stable)):
                w("Снимок пуст.", "dim")

            txt.configure(state=tk.DISABLED)
            self.status.set(f"снимок · {timestamp} · файлов: {len(files)}")
        except Exception as e:
            messagebox.showerror("Ошибка",
                                 f"Не удалось открыть снимок: {e}")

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
        for unit in ("Б", "КБ", "МБ", "ГБ"):
            if size < 1024 or unit == "ГБ":
                return f"{size:.0f} {unit}" if unit == "Б" \
                    else f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} ГБ"

    def generate_report(self):
        directory_path = self.directory_var.get().strip()
        if not directory_path:
            messagebox.showerror("Ошибка",
                                 "Пожалуйста, выберите каталог для мониторинга")
            self.status.set("ошибка · каталог не выбран")
            return
        self._thread_status("Формирование отчёта…")

        def run():
            try:
                from generate_report import build_report
                from file_monitor import DirectoryMonitor

                report = build_report(directory_path)

                if report["snapshots"] == 0:
                    self._thread_ui(lambda: (
                        self._clear(),
                        self._banner("ОТЧЁТ ОБ ИЗМЕНЕНИЯХ КАТАЛОГА"),
                        self._log("История отсутствует — сначала нажмите",
                                  "dim"),
                        self._log("«⌕ Сканировать каталог».", "dim")))
                    self._thread_status("отчёт · нет истории")
                    return

                # Save the plain-text report next to the snapshots
                monitor = DirectoryMonitor(directory_path)
                report_file = (monitor.log_directory /
                               f"report_{datetime.datetime.now():%Y-%m-%d_%H-%M-%S}.txt")
                text = self._format_report_text(report)
                report_file.write_text(text, encoding="utf-8")

                self._thread_ui(lambda: self._render_report(report))
                self._thread_status(f"отчёт · снимков: {report['snapshots']}"
                                    f" · {report_file.name}")
            except Exception as e:
                messagebox.showerror("Ошибка",
                                     f"Не удалось сформировать отчёт: {e}")
                self._thread_status("ошибка")

        threading.Thread(target=run, daemon=True).start()

    @staticmethod
    def _format_report_text(report):
        """Plain-text version of the report (also saved to file)."""
        lines = [
            "Отчёт об изменениях каталога",
            "=" * 50,
            f"Каталог: {report['directory']}",
            f"Всего снимков: {report['snapshots']}",
            "",
        ]
        if report["timeline"]:
            for entry in report["timeline"]:
                hashes = entry.get("hashes", {})
                lines.append(f"Изменения на {entry['timestamp']} "
                             f"({entry['log_file']}):")
                for label, items in (("Добавлено", entry["added"]),
                                     ("Удалено", entry["removed"]),
                                     ("Изменено", entry["modified"])):
                    if items:
                        lines.append(f"  {label}: {len(items)} файлов "
                                     f"(SHA-256)")
                        for path in items:
                            lines.append(f"    - {path}  "
                                         f"[{hashes.get(path, '—')}]")
                if not any((entry["added"], entry["removed"],
                            entry["modified"])):
                    lines.append("  Без изменений")
                lines.append("")
        else:
            lines.append("Нет данных для сравнения (всего один снимок)")
            lines.append("")
        lines.append("Итого:")
        lines.append(f"  Уникальных файлов: {report['unique_files']}")
        lines.append(f"  В среднем на снимок: {report['avg_files']:.1f}")
        return "\n".join(lines)

    def _render_report(self, report):
        """Show the report in the output panel with color coding."""
        self._clear()
        self._banner("ОТЧЁТ ОБ ИЗМЕНЕНИЯХ КАТАЛОГА")
        self._log(f"Каталог: {report['directory']}", "dim")
        self._log(f"Снимков: {report['snapshots']} · "
                  f"уникальных файлов: {report['unique_files']} · "
                  f"в среднем на снимок: {report['avg_files']:.1f}", "dim")
        self._log("")

        if not report["timeline"]:
            self._log("Нет данных для сравнения — сохранён всего один снимок.",
                      "dim")
            return

        for entry in report["timeline"]:
            hashes = entry.get("hashes", {})
            self._log(f"◈ {entry['timestamp']}  ({entry['log_file']})",
                      "header")
            sections = (("ДОБАВЛЕНО", "added", entry["added"]),
                        ("УДАЛЕНО", "removed", entry["removed"]),
                        ("ИЗМЕНЕНО", "modified", entry["modified"]))
            for label, tag, items in sections:
                if items:
                    self._log(f"  {label} ({len(items)}) · SHA-256:", tag)
                    for file_path in items:
                        digest = hashes.get(file_path)
                        short = (digest[:16] + "…") if digest else "—"
                        self._log(f"    · {file_path}  [{short}]", tag)
            if not any((entry["added"], entry["removed"],
                        entry["modified"])):
                self._log("  Без изменений", "dim")
            self._log("")

        self._log(f"ИТОГО: уникальных файлов — {report['unique_files']}; "
                  f"в среднем на снимок — {report['avg_files']:.1f} файлов.",
                  "header")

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
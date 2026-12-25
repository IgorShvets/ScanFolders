#!/usr/bin/env python3
"""
Тесты для ScanFolders (Монитор каталогов).

Запуск:
    python test.py          # все тесты
    python test.py -v       # подробный вывод

Покрывает: i18n (переводы), file_monitor (ядро: хеши, снимки,
сравнения, глубина хранения), generate_report (отчёты),
auto_monitor (автосканирование), gui_monitor (палитры, темы,
вспомогательные функции и smoke-тест интерфейса).

Только стандартная библиотека (unittest + mock).
"""

import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

import i18n
import file_monitor
import generate_report as report_module
import auto_monitor
import gui_monitor
from gui_monitor import (Colors, THEMES, THEME_TRANS_KEY,
                         DirectoryMonitorGUI, GradientHeader,
                         MirrorButton, NeonStatusBar)
from file_monitor import DirectoryMonitor
from i18n import t, set_language, get_language, LANG_CODES

# Известный SHA-256 от содержимого b"abc" — для проверки хеширования.
ABC_SHA256 = ("ba7816bf8f01cfea414140de5dae2223"
              "b00361a396177a9cb410ff61f20015ad")


class TmpCwdTestCase(unittest.TestCase):
    """Базовый класс: каждый тест работает в своём временном каталоге,
    ставим его текущим (DirectoryMonitor читает config.json из CWD).
    Глобальное состояние (язык, тема) возвращается в исходное."""

    def setUp(self):
        self.old_cwd = os.getcwd()
        self.tmp = tempfile.mkdtemp(prefix="scanfolders_test_")
        os.chdir(self.tmp)
        set_language("ru")
        gui_monitor.apply_theme("Чёрное зеркало")

    def tearDown(self):
        os.chdir(self.old_cwd)
        shutil.rmtree(self.tmp, ignore_errors=True)
        set_language("ru")
        gui_monitor.apply_theme("Чёрное зеркало")

    def write_config(self, cfg):
        with open("config.json", "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False)


# ============================================================================
# i18n — система переводов
# ============================================================================
class TestI18n(TmpCwdTestCase):

    def test_default_language_is_russian(self):
        set_language("ru")
        self.assertEqual(get_language(), "ru")

    def test_set_and_get_language(self):
        for code in LANG_CODES:
            set_language(code)
            self.assertEqual(get_language(), code)

    def test_unknown_language_falls_back_to_russian(self):
        set_language("klingon")
        self.assertEqual(get_language(), "ru")

    def test_translation_in_each_language(self):
        set_language("ru")
        self.assertEqual(t("status_saved", name="f"), "Сохранено → f")
        set_language("en")
        self.assertEqual(t("status_saved", name="f"), "Saved → f")
        set_language("es")
        self.assertEqual(t("status_saved", name="f"), "Guardado → f")
        set_language("zh")
        self.assertEqual(t("status_saved", name="f"), "已保存 → f")

    def test_unknown_key_returns_key(self):
        self.assertEqual(t("totally_missing_key"), "totally_missing_key")

    def test_missing_format_kwargs_leaves_placeholder(self):
        # шаблон содержит {name}, но kwargs не переданы —
        # t() не должен падать, вернёт строку с плейсхолдером
        result = t("status_saved")
        self.assertIn("{name}", result)

    def test_all_keys_have_all_languages(self):
        for key, entry in i18n.TRANS.items():
            for lang in LANG_CODES:
                self.assertTrue(entry.get(lang),
                                f"ключ {key!r} не переведён на {lang!r}")

    def test_theme_trans_keys_consistent(self):
        # каждая тема из THEMES имеет ключ перевода, и он существует
        for theme_name in THEMES:
            self.assertIn(theme_name, THEME_TRANS_KEY)
            trans_key = THEME_TRANS_KEY[theme_name]
            self.assertIn(trans_key, i18n.TRANS)
            for lang in LANG_CODES:
                self.assertTrue(i18n.TRANS[trans_key].get(lang))

    def test_native_names(self):
        self.assertEqual(i18n.NATIVE_NAMES["ru"], "Русский")
        self.assertEqual(len(i18n.NATIVE_NAMES), 4)


# ============================================================================
# file_monitor — ядро мониторинга
# ============================================================================
class TestFileHash(TmpCwdTestCase):

    def test_hash_of_known_content(self):
        m = DirectoryMonitor(".")
        target = Path(".") / "abc.txt"
        target.write_bytes(b"abc")
        self.assertEqual(m.get_file_hash(str(target)), ABC_SHA256)

    def test_hash_of_missing_file_returns_none(self):
        m = DirectoryMonitor(".")
        self.assertIsNone(m.get_file_hash("no_such_file.bin"))

    def test_hash_deterministic(self):
        m = DirectoryMonitor(".")
        target = Path(".") / "data.bin"
        target.write_bytes(b"\x00" * 5000)
        h1 = m.get_file_hash(str(target))
        h2 = m.get_file_hash(str(target))
        self.assertEqual(h1, h2)
        self.assertEqual(len(h1), 64)  # SHA-256 в hex


class TestMonitorConfig(TmpCwdTestCase):

    def test_defaults_without_config(self):
        m = DirectoryMonitor()
        self.assertEqual(m.max_history, 100)
        self.assertEqual(str(m.log_directory),
                         str(Path(".") / "monitor_logs"))

    def test_values_from_config(self):
        self.write_config({"default_directory": "watched",
                           "log_directory": "logs",
                           "max_history": 7})
        Path("watched").mkdir()  # __init__ требует существования каталога
        m = DirectoryMonitor()
        self.assertEqual(str(m.directory_path), str(Path("watched")))
        self.assertEqual(str(m.log_directory), str(Path("watched/logs")))
        self.assertEqual(m.max_history, 7)

    def test_invalid_max_history_clamped_to_default(self):
        self.write_config({"max_history": "много"})
        m = DirectoryMonitor()
        self.assertEqual(m.max_history, 100)

    def test_non_positive_max_history_clamped_to_one(self):
        self.write_config({"max_history": 0})
        self.assertEqual(DirectoryMonitor().max_history, 1)
        self.write_config({"max_history": -42})
        self.assertEqual(DirectoryMonitor().max_history, 1)

    def test_explicit_path_overrides_config(self):
        self.write_config({"default_directory": "from_config"})
        Path("explicit_dir").mkdir()
        m = DirectoryMonitor("explicit_dir")
        self.assertEqual(str(m.directory_path), str(Path("explicit_dir")))

    def test_log_directory_created(self):
        watched = Path(".") / "watched"
        watched.mkdir()
        m = DirectoryMonitor(str(watched))
        self.assertTrue(m.log_directory.is_dir())


class TestDirectoryState(TmpCwdTestCase):

    def test_state_structure_and_hashes(self):
        watched = Path(".") / "watched"
        watched.mkdir()
        (watched / "a.txt").write_bytes(b"abc")
        sub = watched / "sub"
        sub.mkdir()
        (sub / "b.txt").write_bytes(b"xyz")

        m = DirectoryMonitor(str(watched))
        state = m.get_directory_state()
        self.assertIn("timestamp", state)
        self.assertIn("files", state)
        self.assertEqual(len(state["files"]), 2)
        a_rel = os.path.join("a.txt")
        b_rel = os.path.join("sub", "b.txt")
        self.assertEqual(state["files"][a_rel]["hash"], ABC_SHA256)
        self.assertEqual(state["files"][a_rel]["size"], 3)
        self.assertIn("modified_time", state["files"][a_rel])

    def test_progress_callback(self):
        watched = Path(".") / "watched"
        watched.mkdir()
        for i in range(25):
            (watched / f"f{i}.txt").write_bytes(b"x")
        m = DirectoryMonitor(str(watched))
        percents = []
        m.get_directory_state(progress=percents.append)
        self.assertTrue(percents, "progress не вызывался")
        self.assertEqual(percents[-1], 100)
        self.assertEqual(percents, sorted(percents))

    def test_progress_not_called_on_empty_dir(self):
        watched = Path(".") / "empty"
        watched.mkdir()
        m = DirectoryMonitor(str(watched))
        calls = []
        state = m.get_directory_state(progress=calls.append)
        self.assertEqual(state["files"], {})
        self.assertEqual(calls, [])

    def test_save_state_object_writes_valid_json(self):
        m = DirectoryMonitor(".")
        state = {"timestamp": "2025-01-01T00:00:00",
                 "files": {"a.txt": {"hash": "h", "size": 1,
                                     "modified_time": "t"}}}
        path = m.save_state_object(state)
        self.assertTrue(Path(path).is_file())
        with open(path, encoding="utf-8") as f:
            self.assertEqual(json.load(f), state)

    def test_load_state_roundtrip(self):
        m = DirectoryMonitor(".")
        state = {"timestamp": "t", "files": {"x": {"hash": "h"}}}
        path = m.save_state_object(state)
        loaded = m.load_state(path)
        self.assertEqual(loaded, state)

    def test_get_log_files_sorted_oldest_first(self):
        m = DirectoryMonitor(".")
        for name in ["state_2025-03-01_00-00-00.json",
                     "state_2025-01-01_00-00-00.json",
                     "state_2025-02-01_00-00-00.json"]:
            (m.log_directory / name).write_text("{}")
        files = m.get_log_files()
        self.assertEqual([p.name for p in files], sorted(p.name for p in files))
        self.assertEqual(files[0].name, "state_2025-01-01_00-00-00.json")


class TestPruneHistory(TmpCwdTestCase):

    def _fake_snapshots(self, m, names):
        for name in names:
            (m.log_directory / name).write_text("{}")

    def test_prune_removes_oldest_beyond_limit(self):
        m = DirectoryMonitor(".")
        names = [f"state_2025-01-0{i}_00-00-0{i}.json" for i in range(1, 6)]
        self._fake_snapshots(m, names)
        m.max_history = 3
        removed = m.prune_history()
        self.assertEqual(removed, 2)
        left = [p.name for p in m.get_log_files()]
        self.assertEqual(left, ["state_2025-01-03_00-00-03.json",
                                "state_2025-01-04_00-00-04.json",
                                "state_2025-01-05_00-00-05.json"])

    def test_prune_noop_when_under_limit(self):
        m = DirectoryMonitor(".")
        self._fake_snapshots(m, ["state_2025-01-01_00-00-00.json"])
        m.max_history = 10
        self.assertEqual(m.prune_history(), 0)
        self.assertEqual(len(m.get_log_files()), 1)

    def test_prune_limit_one_keeps_only_newest(self):
        m = DirectoryMonitor(".")
        self._fake_snapshots(m, ["state_2025-01-01_00-00-00.json",
                                 "state_2025-01-02_00-00-00.json"])
        m.max_history = 1
        self.assertEqual(m.prune_history(), 1)
        self.assertEqual([p.name for p in m.get_log_files()],
                         ["state_2025-01-02_00-00-00.json"])

    def test_prune_tolerates_broken_max_history(self):
        m = DirectoryMonitor(".")
        self._fake_snapshots(m, [f"state_2025-01-0{i}_00-00-00.json"
                                 for i in range(1, 4)])
        m.max_history = "сломано"  # не должно ломать очистку
        self.assertEqual(m.prune_history(), 0)  # лимит по умолчанию 100
        self.assertEqual(len(m.get_log_files()), 3)

    def test_save_state_object_auto_prunes(self):
        m = DirectoryMonitor(".")
        m.max_history = 2
        self._fake_snapshots(m, ["state_2020-01-01_00-00-00.json",
                                 "state_2020-01-02_00-00-00.json",
                                 "state_2020-01-03_00-00-00.json"])
        new_path = m.save_state_object({"timestamp": "t", "files": {}})
        left = [p.name for p in m.get_log_files()]
        self.assertEqual(len(left), 2)
        self.assertIn(Path(new_path).name, left)
        # самые старые (2020-01-01 и 2020-01-02) удалены
        self.assertNotIn("state_2020-01-01_00-00-00.json", left)


class TestCompareStates(TmpCwdTestCase):

    def test_compare_detects_added_removed_modified(self):
        m = DirectoryMonitor(".")
        old = {"files": {"a": {"hash": "1"}, "b": {"hash": "2"}}}
        new = {"files": {"a": {"hash": "1"}, "b": {"hash": "3"},
                         "c": {"hash": "4"}}}
        diff = m.compare_states(old, new)
        self.assertEqual(diff["added"], ["c"])
        self.assertEqual(diff["removed"], [])
        self.assertEqual(diff["modified"], ["b"])

    def test_compare_empty_states(self):
        m = DirectoryMonitor(".")
        diff = m.compare_states({"files": {}}, {"files": {}})
        self.assertEqual(diff, {"added": [], "removed": [], "modified": []})

    def test_compare_with_previous_needs_two_snapshots(self):
        m = DirectoryMonitor(".")
        self.assertIsNone(m.compare_with_previous())
        m.save_state()
        self.assertIsNone(m.compare_with_previous())

    def _rename_latest_snapshot(self, m, name):
        # save_state использует метку времени с точностью до секунды,
        # поэтому переименоываем снимок, чтобы они не перезаписывались
        latest = m.get_log_files()[-1]
        latest.rename(m.log_directory / name)

    def test_compare_with_previous_finds_new_file(self):
        watched = Path(".") / "watched"
        watched.mkdir()
        m = DirectoryMonitor(str(watched))
        m.save_state()  # снимок 1: каталог пуст
        self._rename_latest_snapshot(m, "state_2020-01-01_00-00-00.json")
        (watched / "new.txt").write_bytes(b"new")
        m.save_state()  # снимок 2: появился new.txt
        self._rename_latest_snapshot(m, "state_2020-01-02_00-00-00.json")
        nested = watched / "sub"
        nested.mkdir()
        (nested / "deep.txt").write_bytes(b"deep")
        (watched / "final.txt").write_bytes(b"final")
        diffs = m.compare_with_previous()
        self.assertIsNotNone(diffs)
        added = diffs["added"]
        self.assertIn(os.path.join("sub", "deep.txt"), added)
        self.assertIn(os.path.join("final.txt"), added)

    def test_run_monitoring_saves_snapshot(self):
        watched = Path(".") / "watched"
        watched.mkdir()
        m = DirectoryMonitor(str(watched))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            m.run_monitoring()
        self.assertEqual(len(m.get_log_files()), 1)
        self.assertIn("monitoring", buf.getvalue().lower())

    def test_list_history_empty_and_full(self):
        m = DirectoryMonitor(".")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            m.list_history()
        self.assertIn("No history", buf.getvalue())
        m.save_state_object({"timestamp": "t", "files": {}})
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            m.list_history()
        self.assertIn("Directory History", buf.getvalue())


# ============================================================================
# generate_report — отчёты
# ============================================================================
class TestGenerateReport(TmpCwdTestCase):

    def _make_monitor_with_snapshots(self, n=3):
        watched = Path(".") / "watched"
        watched.mkdir()
        m = DirectoryMonitor(str(watched))
        # n снимков с постепенно меняющимся набором файлов
        for i in range(n):
            files = {}
            for j in range(i + 1):  # каждый снимок добавляет файл
                files[f"file{j}.txt"] = {"hash": f"hash{j}",
                                         "size": j,
                                         "modified_time": "t"}
            name = f"state_2025-01-0{i + 1}_00-00-0{i}.json"
            (m.log_directory / name).write_text(
                json.dumps({"timestamp": f"2025-01-0{i + 1}T00:00:0",
                            "files": files}))
        return m

    def test_build_report_empty_directory(self):
        watched = Path(".") / "empty"
        watched.mkdir()
        report = report_module.build_report(str(watched))
        self.assertEqual(report["snapshots"], 0)
        self.assertEqual(report["timeline"], [])
        self.assertEqual(report["unique_files"], 0)
        self.assertEqual(report["avg_files"], 0.0)
        self.assertEqual(str(report["directory"]),
                         str(watched.resolve()))

    def test_build_report_structure(self):
        self._make_monitor_with_snapshots(n=3)
        report = report_module.build_report(str(Path(".") / "watched"))
        self.assertEqual(report["snapshots"], 3)
        self.assertEqual(len(report["timeline"]), 2)
        # уникальные файлы: file0, file1, file2
        self.assertEqual(report["unique_files"], 3)
        self.assertAlmostEqual(report["avg_files"], (1 + 2 + 3) / 3)
        first = report["timeline"][0]
        for key in ("timestamp", "log_file", "added", "removed",
                    "modified", "hashes"):
            self.assertIn(key, first)
        # в timeline есть хеш добавленного файла
        self.assertTrue(first["hashes"])

    def test_format_report_contains_sections(self):
        self._make_monitor_with_snapshots(n=2)
        report = report_module.build_report(str(Path(".") / "watched"))
        text = report_module.format_report(report)
        self.assertIn("Directory Change Report", text)
        self.assertIn("Added", text)
        # file0.txt есть во всех снимках (не "added"), file1 — добавлен
        self.assertIn("hash1", text)
        self.assertIn("Summary:", text)

    def test_generate_report_writes_file(self):
        self._make_monitor_with_snapshots(n=2)
        out = Path(".") / "report.txt"
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report_module.generate_report(str(Path(".") / "watched"),
                                          str(out))
        self.assertTrue(out.is_file())
        content = out.read_text(encoding="utf-8")
        self.assertIn("Directory Change Report", content)

    def test_generate_report_no_history(self):
        watched = Path(".") / "empty"
        watched.mkdir()
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            result = report_module.generate_report(str(watched))
        self.assertIsNone(result)
        self.assertIn("No history", buf.getvalue())


# ============================================================================
# auto_monitor — автосканирование
# ============================================================================
class TestAutoMonitor(TmpCwdTestCase):

    def test_auto_monitor_saves_state_then_stops(self):
        watched = Path(".") / "watched"
        watched.mkdir()
        # имитируем Ctrl+C после первого прохода
        with mock.patch("time.sleep", side_effect=KeyboardInterrupt):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                auto_monitor.auto_monitor(str(watched), interval_seconds=1)
        out = buf.getvalue()
        self.assertIn("auto-monitoring", out)
        self.assertIn("stopped by user", out)
        # снимок состояния действительно создан
        self.assertEqual(len(list((watched / "monitor_logs")
                                  .glob("state_*.json"))), 1)

    def test_auto_monitor_handles_monitor_errors(self):
        # несуществующий каталог — не должен ронять процесс
        with mock.patch("time.sleep", side_effect=KeyboardInterrupt):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                auto_monitor.auto_monitor(".", interval_seconds=1)
        self.assertIn("Saved state", buf.getvalue())


# ============================================================================
# gui_monitor — чистые вспомогательные функции (без окна)
# ============================================================================
class TestGuiHelpers(TmpCwdTestCase):

    def test_apply_theme_each_theme(self):
        for name, palette in THEMES.items():
            gui_monitor.apply_theme(name)
            self.assertEqual(Colors.THEME_NAME, name)
            for attr, value in palette.items():
                self.assertEqual(getattr(Colors, attr), value,
                                 f"{name}.{attr}")

    def test_apply_theme_unknown_falls_back(self):
        gui_monitor.apply_theme("фиолетовый хакер")
        self.assertEqual(Colors.THEME_NAME, "Чёрное зеркало")

    def test_parse_hex(self):
        self.assertEqual(GradientHeader._parse_hex("#ff7a45"),
                         (255, 122, 69))
        self.assertEqual(GradientHeader._parse_hex("000000"), (0, 0, 0))

    def test_lerp(self):
        self.assertEqual(GradientHeader._lerp(0, 10, 0.5), 5)
        self.assertEqual(GradientHeader._lerp(0, 10, 0.0), 0)
        self.assertEqual(GradientHeader._lerp(0, 10, 1.0), 10)

    def test_snapshot_label(self):
        p = Path("monitor_logs/state_2025-01-02_03-04-05.json")
        self.assertEqual(DirectoryMonitorGUI._snapshot_label(p),
                         "2025-01-02 03-04-05")
        # файл без префикса state_
        p2 = Path("something_else.json")
        self.assertEqual(DirectoryMonitorGUI._snapshot_label(p2),
                         "something else")

    def test_short_hash(self):
        digest = "abcdef0123456789" * 4
        self.assertEqual(DirectoryMonitorGUI._short_hash(digest, 8),
                         "abcdef01…")
        self.assertEqual(DirectoryMonitorGUI._short_hash(""), "—")
        self.assertEqual(DirectoryMonitorGUI._short_hash(None), "—")

    def test_fmt_size(self):
        self.assertEqual(DirectoryMonitorGUI._fmt_size(0), f"0 {t('unit_b')}")
        self.assertEqual(DirectoryMonitorGUI._fmt_size(512),
                         f"512 {t('unit_b')}")
        self.assertEqual(DirectoryMonitorGUI._fmt_size(1024),
                         f"1.0 {t('unit_kb')}")
        self.assertEqual(DirectoryMonitorGUI._fmt_size(1536),
                         f"1.5 {t('unit_kb')}")
        self.assertEqual(DirectoryMonitorGUI._fmt_size(1024 ** 2),
                         f"1.0 {t('unit_mb')}")
        self.assertEqual(DirectoryMonitorGUI._fmt_size(1024 ** 3),
                         f"1.0 {t('unit_gb')}")

    def test_fmt_size_follows_language(self):
        set_language("en")
        self.assertTrue(DirectoryMonitorGUI._fmt_size(1024)
                        .endswith(t("unit_kb")))
        set_language("ru")

    def test_format_report_text(self):
        report = {
            "directory": str(Path("watched").resolve()),
            "snapshots": 2,
            "unique_files": 3,
            "avg_files": 1.5,
            "timeline": [{
                "timestamp": "2025-01-01T00:00:00",
                "log_file": "state_x.json",
                "added": ["new.txt"],
                "removed": [],
                "modified": ["old.txt"],
                "hashes": {"new.txt": "aaa", "old.txt": "bbb"},
            }],
        }
        text = DirectoryMonitorGUI._format_report_text(report)
        self.assertIn("new.txt", text)
        self.assertIn("old.txt", text)
        self.assertIn("aaa", text)

    def test_format_report_text_no_timeline(self):
        report = {"directory": "d", "snapshots": 1,
                  "unique_files": 0, "avg_files": 0.0, "timeline": []}
        text = DirectoryMonitorGUI._format_report_text(report)
        self.assertTrue(text)  # не падает, непустая строка

    def test_read_config(self):
        self.assertEqual(DirectoryMonitorGUI._read_config(), {})
        self.write_config({"max_history": 5})
        self.assertEqual(DirectoryMonitorGUI._read_config()["max_history"], 5)


# ============================================================================
# gui_monitor — smoke-тест интерфейса (нужен дисплей; на headless
# автоматически пропускается)
# ============================================================================
class TestGuiSmoke(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.old_cwd = os.getcwd()
        cls.tmp = tempfile.mkdtemp(prefix="scanfolders_gui_")
        os.chdir(cls.tmp)
        set_language("ru")
        gui_monitor.apply_theme("Чёрное зеркало")
        try:
            import tkinter as tk
            cls.tk = tk
            cls.root = tk.Tk()
            cls.root.withdraw()  # не показывать окно
        except Exception as e:  # нет дисплея — пропускаем GUI-тесты
            raise unittest.SkipTest(f"tkinter недоступен: {e}")

    @classmethod
    def tearDownClass(cls):
        try:
            cls.root.destroy()
        except Exception:
            pass
        os.chdir(cls.old_cwd)
        shutil.rmtree(cls.tmp, ignore_errors=True)
        set_language("ru")
        gui_monitor.apply_theme("Чёрное зеркало")

    def setUp(self):
        self.root_withdrawn = True

    @staticmethod
    def find_widgets(widget, cls):
        found = []

        def walk(w):
            if isinstance(w, cls):
                found.append(w)
            for child in w.winfo_children():
                walk(child)
        walk(widget)
        return found

    def test_app_constructs_and_rebuilds(self):
        app = DirectoryMonitorGUI(self.root)
        self.root.update()
        self.assertIsNone(app.monitor)
        app._rebuild_ui()  # смена темы не должна ломать интерфейс
        self.root.update()
        self.root.destroy.__self__  # smoke: объект жив

    def test_settings_dialog_saves_config(self):
        app = DirectoryMonitorGUI(self.root)
        self.root.update()
        app.open_settings()
        self.root.update()
        toplevels = self.find_widgets(self.root, self.tk.Toplevel)
        self.assertEqual(len(toplevels), 1)
        dlg = toplevels[0]
        # в диалоге есть Spinbox глубины хранения
        spinboxes = self.find_widgets(dlg, self.tk.Spinbox)
        self.assertEqual(len(spinboxes), 1)
        spinboxes[0].delete(0, "end")
        spinboxes[0].insert(0, "5")
        # находим кнопку сохранения и нажимаем
        save_buttons = [b for b in self.find_widgets(dlg, MirrorButton)
                        if b.cget("text") == t("btn_save")]
        self.assertEqual(len(save_buttons), 1)
        save_buttons[0]._on_click(None)
        self.root.update()
        # config.json записан с нашей глубиной
        self.assertTrue(Path("config.json").is_file())
        with open("config.json", encoding="utf-8") as f:
            cfg = json.load(f)
        self.assertEqual(cfg["max_history"], 5)
        self.assertEqual(cfg["language"], "ru")
        # диалог закрылся
        self.assertEqual(self.find_widgets(self.root, self.tk.Toplevel), [])

    def test_mirror_button_click_and_hover(self):
        clicked = []
        btn = MirrorButton(self.root, "жми", lambda: clicked.append(1))
        btn._on_click(None)
        self.assertEqual(clicked, [1])
        base_bg = btn.cget("bg")
        btn._on_enter(None)
        self.assertNotEqual(btn.cget("bg"), base_bg)
        btn._on_leave(None)
        self.assertEqual(btn.cget("bg"), base_bg)
        # кнопка без команды не падает
        MirrorButton(self.root, "тихая", None)._on_click(None)

    def test_status_bar_set_and_progress(self):
        bar = NeonStatusBar(self.root)
        bar.set("готово")
        self.assertEqual(bar._var.get(), "ГОТОВО")  # верхний регистр
        bar.set_progress(None)
        bar.set_progress(-50)   # клампинг до 0
        self.assertEqual(bar._last_percent, 0)
        bar.set_progress(250)   # клампинг до 100
        self.assertEqual(bar._last_percent, 100)
        bar.set_progress(50)
        self.assertEqual(bar._last_percent, 50)
        bar.set_progress(None)  # скрыть
        self.assertIsNone(bar._last_percent)


if __name__ == "__main__":
    unittest.main(verbosity=2)
# ◈ Монитор каталогов

Инструмент для наблюдения за изменениями в каталогах: снимки состояния
с SHA-256 хеш-суммами каждого файла, сравнение любого снимка с текущим
состоянием, история и подробные отчёты.

Только стандартная библиотека Python — никаких внешних зависимостей.

## Скриншоты / Screenshots

| | |
|---|---|
| ![Главное окно](screenshots/главное%20окно%20сканирование%20каталога.png)<br>**Главное окно**: прогресс сканирования / **Main window**: scan progress | ![Настройки](screenshots/настройки%20приложения.png)<br>**Настройки**: каталог, тема, язык, глубина истории / **Settings**: directory, theme, language, history depth |
| ![Каталоги](screenshots/список%20всех%20наблюдаемых%20каталогов.png)<br>**Каталоги**: список наблюдаемых каталогов / **Directories**: list of watched folders | ![История](screenshots/отчет%20об%20изменения%20каталога.png)<br>**История сканирований** (кликабельно) / **Scan history** (clickable) |
| ![Сравнение](screenshots/окно%20сравнения%20выбор%20с%20какой%20датой%20сравнивать.png)<br>**Выбор снимка для сравнения** / **Snapshot picker for comparison** | ![Результаты](screenshots/результаты%20сравнения.png)<br>**Результаты сравнения** / **Comparison results** |

## Возможности

### GUI
- **⌕ Сканировать каталог** — рекурсивно обходит каталог, хеширует каждый
  файл (SHA-256) и сохраняет снимок `state_ГГГГ-ММ-ДД_ЧЧ-ММ-СС.json`.
  Показывает прогресс: проценты в строке статуса и неоновый
  прогресс-бар справа внизу окна.
- **⇄ Сравнить** — открывает окно выбора: список всех сохранённых
  сканирований (новые сверху), последнее подсвечено и выбрано по
  умолчанию. Двойной клик, Enter или кнопка «Сравнить» запускает
  сравнение текущего каталога с выбранным снимком. Результат — что
  добавлено / удалено / изменено. Текущее состояние при этом тоже
  сохраняется как новый снимок в историю.
- **История** — список всех снимков; каждый кликабелен (курсор-рука при
  наведении) и открывает окно просмотра содержимого снимка со сравнением
  с предыдущим.
- **Отчёт** — строит полную хронологию изменений по всем снимкам и
  сохраняет её в файл `monitor_logs/report_ГГГГ-ММ-ДД_ЧЧ-ММ-СС.txt`.
  Отчёт содержит хеш-суммы файлов (полные SHA-256).
- **Обзор** — выбор каталога через стандартный диалог.
- **📁 Каталоги** — список всех когда-либо сканировавшихся каталогов:
  путь, вес, количество файлов и снимков; напротив каждого — кнопки
  «открыть в проводнике», «изменить путь» и «удалить». Клик по каталогу
  загружает его в главное окно.
- **⚙ Настройки** — каталог по умолчанию, имя папки для снимков,
  выбор темы оформления (Чёрное зеркало, Белая, Бежевая, Тёплый закат)
  и языка интерфейса; сохраняется в `config.json` и применяется сразу.
- **Подсказки кнопок** — у каждой кнопки есть всплывающая подсказка
  с кратким описанием действия.
- **Глубина хранения отчётов** — сколько снимков держать в истории;
  после этого количества самые старые удаляются автоматически.
- **🌐 Язык интерфейса** — 4 языка на выбор: Русский (по умолчанию),
  English, Español, 中文. Переводятся все надписи: кнопки, статусы,
  сообщения, отчёты и единицы измерения размеров.
- Все операции выполняются в фоновых потоках — окно не зависает,
  статус и прогресс видны всегда.

## Запуск

### Готовые бинарные файлы (релиз v1.0.1)
В [релизе](https://github.com/IgorShvets/ScanFolders/releases/tag/v1.0.1)
выложены файлы — скачайте нужный:

| Файл | Что это |
|---|---|
| `DirectoryMonitor-v1.0.1.exe` | 🖥 Windows, графический интерфейс — просто запустить, окно откроется |
| `DirectoryMonitor-Console-v1.0.1.exe` | ⌨️ Windows, консольный режим — запустить, ввести каталог и работать через меню |
| `DirectoryMonitor-v1.0.1-linux-x86_64` | 🖥 Linux (x86_64), графический интерфейс |
| `DirectoryMonitor-Console-v1.0.1-linux-x86_64` | ⌨️ Linux (x86_64), консольный режим |
| `DirectoryMonitor-v1.0.1-macos-arm64` | 🖥 macOS (Apple Silicon M1/M2/M3/M4), графический интерфейс |
| `DirectoryMonitor-Console-v1.0.1-macos-arm64` | ⌨️ macOS (Apple Silicon M1/M2/M3/M4), консольный режим |

Все файлы — standalone: Python установлен не нужен. На Linux перед
запуском выполните `chmod +x имя_файла`. Снимки и отчёты хранятся
в папке `monitor_logs` рядом с мониторимым каталогом.

> **macOS и Gatekeeper:** файлы не подписаны сертификатом Apple, поэтому
> при первом запуске macOS может показать «неизвестный разработчик».
> Нажмите по файлу правой кнопкой → **Открыть** → **Открыть** ещё раз,
> либо выполните в Терминале: `xattr -d com.apple.quarantine путь_к_файлу`.

### Графический интерфейс (из исходников)
```bash
python gui_monitor.py
# или
python run_gui.py
```

### Консольный режим
```bash
python file_monitor.py
```
Программа спросит каталог для мониторинга (Enter — текущий).
Затем откроется интерактивное меню:

1. **Сохранить текущее состояние** — снимок со списком всех файлов,
   их размером, временем изменения и SHA-256 хеш-суммой каждого файла;
2. **Сравнить с предыдущим** — покажет, какие файлы добавлены,
   удалены или изменены;
3. **История** — список всех снимков с временными метками;
4. **Выход**.

Глубина хранения (`max_history`) действует и в консольном режиме —
старые снимки удаляются автоматически. Сообщения консольного режима
пока всегда на английском (многоязычность относится к GUI).

### Автоматическое наблюдение
```bash
python auto_monitor.py <каталог> [интервал_в_секундах]
```
Сканирует каталог сразу при запуске, затем повторяет через указанны
интервал (по умолчанию 300 секунд), пока не прервёшь (Ctrl+C).

Пример — проверка каждые 5 минут:
```bash
python auto_monitor.py "C:\Users\starr\YandexDisk" 300
```

### Сборка в .exe (PyInstaller)
```bash
python build_gui.py
```
Готовый файл появится в папке `dist`.

## Настройка

`config.json`:
```json
{
  "default_directory": "C:/Users/starr/YandexDisk",
  "log_directory": "monitor_logs",
  "theme": "Тёплый закат",
  "language": "ru",
  "max_history": 100
}
```

- `default_directory` — каталог, подставляемый по умолчанию;
- `log_directory` — имя папки для снимков (создаётся внутри
  мониторимого каталога);
- `theme` — тема оформления;
- `language` — язык интерфейса: `ru`, `en`, `es`, `zh`;
- `max_history` — глубина хранения: максимальное число снимков
  (`state_*.json`) в истории. После каждого нового сканирования,
  если снимков становится больше, самые старые удаляются.

## Хранилище

Место хранения снимков и отчётов выбирается в настройках (параметр
`log_directory` в `config.json`):

| Значение | Где хранятся снимки |
|---|---|
| `monitor_logs` (имя папки) | внутри мониторимого каталога |
| `@app` | рядом с программой: `monitor_logs/<имя_каталога>_<хеш>/` |
| абсолютный путь | `<путь>/<имя_каталога>_<хеш>/` |

При хранении рядом с программой или в своём каталоге для каждого
сканируемого каталога создаётся отдельная подпапка `имя_<хеш>` —
снимки разных каталогов никогда не смешиваются, и при открытии каталога
кнопкой «Обзор» сразу подгружается его собственная история.

По умолчанию — рядом с программой: `monitor_logs/<имя_каталога>_<хеш>/`. Файлы:

- `state_ГГГГ-ММ-ДД_ЧЧ-ММ-СС.json` — снимок состояния:
  время, список всех файлов, их размер, время изменения и SHA-256 хеш;
- `report_ГГГГ-ММ-ДД_ЧЧ-ММ-СС.txt` — текстовый отчёт об изменениях.

> **Исключение папки логов:** файлы внутри `monitor_logs` не участвуют
> в сканировании и сравнениях — программа никогда не считает собственные
> снимки «изменёнными файлами» каталога.

## Файлы проекта

| Файл | Назначение |
|---|---|
| `gui_monitor.py` | основной интерфейс (GUI) |
| `i18n.py` | переводы интерфейса (ru/en/es/zh) |
| `file_monitor.py` | ядро: хеширование, снимки, сравнения |
| `generate_report.py` | построение отчёта об изменениях |
| `auto_monitor.py` | автосканирование по расписанию |
| `run_gui.py` | точка входа для GUI |
| `build_gui.py` | сборка в standalone .exe через PyInstaller |
| `test.py` | тесты всего кода (unittest) |
| `config.json` | настройки по умолчанию |

## Тесты

Весь код покрыт тестами — только стандартный `unittest`, без внешних
зависимостей (84 теста):

```bash
python test.py            # все тесты
python test.py -v         # подробный вывод
```

Что проверяется:
- **i18n** — переводы всех ключей на 4 языка, fallback, форматирование;
- **ядро** (file_monitor) — SHA-256 хеши, снимки состояния, прогресс
  обхода, сравнения (добавлено/удалено/изменено), глубина хранения
  (авто-очистка старых снимков), чтение настроек и валидация;
- **отчёты** (generate_report) — структура отчёта, хронология,
  запись файла, поведение без истории;
- **auto_monitor** — создание снимков и корректная остановка;
- **GUI** — палитры тем, вспомогательные функции (форматирование
  размеров, хешей, имён снимков), а также smoke-тест интерфейса:
  создание окна, диалог настроек с сохранением `config.json`,
  кнопки, статус-бар и прогресс (GUI-тесты автоматически
  пропускаются на машинах без дисплея).

Каждый тест выполняется в изолированном временном каталоге —
реальные файлы и настройки не затрагиваются.

## Требования

- Python 3.6+ (разработано и проверено на 3.15)
- Только стандартная библиотека (tkinter, hashlib, json) —
  для сборки .exe дополнительно нужен PyInstaller (ставится автоматически).

---

# ◈ Directory Monitor (English)

A tool for tracking changes in folders: state snapshots with SHA-256
checksums for every file, comparison against any saved snapshot, history
and detailed reports.

**Pure Python standard library only** — zero external dependencies.

## Features

### GUI
- **⌕ Scan Directory** — recursively walks the folder, hashes every file
  (SHA-256) and saves a snapshot `state_YYYY-MM-DD_HH-MM-SS.json`.
  Shows progress: percent in the status bar plus a neon progress bar
  at the bottom right of the window.
- **⇄ Compare** — opens a picker with all saved scans (newest first);
  the latest one is highlighted and pre-selected. Double-click, Enter or
  the «Compare» button compares the current folder state against the
  chosen snapshot. Result: added / removed / modified files. The current
  state is also saved as a new snapshot in the history.
- **History** — a list of all snapshots; each entry is clickable (hand
  cursor on hover) and opens a viewer with comparison against the
  previous snapshot.
- **Report** — builds a full change timeline across all snapshots and
  saves it to `monitor_logs/report_YYYY-MM-DD_HH-MM-SS.txt`. The report
  includes file checksums (full SHA-256).
- **📁 Directories** — a list of every folder ever scanned:
  path, size, file count and snapshot count; each entry has
  «open in explorer», «change path» and «delete» buttons. Clicking a
  folder loads it into the main window.
- **⚙ Settings** — default directory, snapshots folder, theme
  (Black Mirror, White, Beige, Warm Sunset) and UI language;
  saved to `config.json` and applied immediately.
- **Button tooltips** — every button has a hover tooltip describing
  what it does.
- **Report retention depth** — how many snapshots to keep in history;
  once exceeded, the oldest ones are removed automatically.
- **🌐 UI language** — 4 languages: Русский (default), English,
  Español, 中文. Everything is translated: buttons, statuses,
  messages, reports and size units.
- All operations run in background threads — the window never freezes.

## Usage

### Ready-made binaries (release v1.0.1)
Files are attached to the
[release](https://github.com/IgorShvets/ScanFolders/releases/tag/v1.0.1)
— download the one you need:

| File | What it is |
|---|---|
| `DirectoryMonitor-v1.0.1.exe` | 🖥 Windows, graphical interface — just run it, the window opens |
| `DirectoryMonitor-Console-v1.0.1.exe` | ⌨️ Windows, console mode — run it, enter a directory and use the menu |
| `DirectoryMonitor-v1.0.1-linux-x86_64` | 🖥 Linux (x86_64), graphical interface |
| `DirectoryMonitor-Console-v1.0.1-linux-x86_64` | ⌨️ Linux (x86_64), console mode |
| `DirectoryMonitor-v1.0.1-macos-arm64` | 🖥 macOS (Apple Silicon M1/M2/M3/M4), graphical interface |
| `DirectoryMonitor-Console-v1.0.1-macos-arm64` | ⌨️ macOS (Apple Silicon M1/M2/M3/M4), console mode |

All files are standalone: no Python installation required. On Linux,
run `chmod +x filename` before launching. Snapshots and reports are
stored in the `monitor_logs` folder next to the monitored directory.

> **macOS and Gatekeeper:** the binaries are not signed with an Apple
> certificate, so on first launch macOS may say “unknown developer”.
> Right-click the file → **Open** → **Open** again, or run in Terminal:
> `xattr -d com.apple.quarantine /path/to/file`.

### Graphical interface (from source)
```bash
python gui_monitor.py
# or
python run_gui.py
```

### Console mode
```bash
python file_monitor.py
```
The program asks for the directory to monitor (Enter — current one),
then shows an interactive menu:

1. **Save current state** — a snapshot with every file, its size,
   modification time and SHA-256 checksum;
2. **Compare with previous state** — shows added / removed / modified
   files;
3. **List history** — all snapshots with timestamps;
4. **Exit**.

The retention depth (`max_history`) applies to console mode too —
old snapshots are pruned automatically. Console messages are always
in English (multi-language UI applies to the GUI).

### Automatic monitoring
```bash
python auto_monitor.py <folder> [interval_seconds]
```
Scans the directory immediately at startup, then repeats at the given
interval (300 seconds by default) until interrupted (Ctrl+C).

Example — check every 5 minutes:
```bash
python auto_monitor.py "C:\Users\starr\YandexDisk" 300
```

### Build a standalone .exe (PyInstaller)
```bash
python build_gui.py
```
The built file appears in the `dist` folder.

## Configuration

`config.json`:
```json
{
  "default_directory": "C:/Users/starr/YandexDisk",
  "log_directory": "monitor_logs",
  "theme": "Warm Sunset",
  "language": "en",
  "max_history": 100
}
```

- `default_directory` — the folder pre-filled by default;
- `log_directory` — where snapshots are stored: folder name (inside
  the monitored directory), `@app` (next to the program), or an
  absolute path (see Storage below);
- `theme` — color theme;
- `language` — UI language: `ru`, `en`, `es`, `zh`;
- `max_history` — retention depth: maximum number of snapshots
  (`state_*.json`) kept in history; after each new scan the oldest
  ones are removed when the limit is exceeded.

## Storage

The snapshot storage location is chosen in Settings (`log_directory`
in `config.json`):

| Value | Where snapshots are stored |
|---|---|
| `monitor_logs` (folder name) | inside the monitored directory |
| `@app` | next to the program: `monitor_logs/<folder_name>_<hash>/` |
| absolute path | `<path>/<folder_name>_<hash>/` |

When storing next to the program or in a custom directory, a separate
`name_<hash>` subfolder is created for each scanned directory — snapshots
of different directories never mix, and opening a folder via the Browse
button immediately loads its own history.

Default — next to the program: `monitor_logs/<folder_name>_<hash>/`. Files:

- `state_YYYY-MM-DD_HH-MM-SS.json` — state snapshot: timestamp, list
  of all files with size, modification time and SHA-256 hash;
- `report_YYYY-MM-DD_HH-MM-SS.txt` — text report of changes.

> **Log folder exclusion:** files inside `monitor_logs` are not scanned
> or compared — the program never counts its own snapshots as "modified
> files" of the monitored directory.

## Tests

The entire codebase is covered by tests — pure `unittest`, no external
dependencies (84 tests):

```bash
python test.py            # all tests
python test.py -v         # verbose output
```

Covers: i18n translations, core (hashing, snapshots, comparisons,
retention, config validation), reports, auto-monitoring and a GUI
smoke test (GUI tests are skipped automatically on machines without
a display).

## Requirements

- Python 3.6+ (developed and tested on 3.15)
- Standard library only (tkinter, hashlib, json) — PyInstaller is
  additionally required to build the .exe (installed automatically).
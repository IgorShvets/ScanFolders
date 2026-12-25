# -*- coding: utf-8 -*-
"""
i18n — interface translation system for Directory Monitor.

Supported languages: Russian (default), English, Spanish, Chinese.
All UI strings go through t("key"), which returns the translation
for the currently active language.
"""

LANG_CODES = ["ru", "en", "es", "zh"]

# Language names are always shown in their native form.
NATIVE_NAMES = {
    "ru": "Русский",
    "en": "English",
    "es": "Español",
    "zh": "中文",
}

_LANG = ["ru"]  # mutable current language


def set_language(code):
    """Activate a language; unknown codes fall back to Russian."""
    _LANG[0] = code if code in LANG_CODES else "ru"


def get_language():
    return _LANG[0]


def t(key, **kwargs):
    """Translate a key; optional format placeholders via **kwargs."""
    entry = TRANS.get(key)
    if entry is None:
        return key
    text = entry.get(_LANG[0]) or entry.get("ru") or key
    if kwargs:
        try:
            text = text.format(**kwargs)
        except (KeyError, IndexError, ValueError):
            pass
    return text


# ----------------------------------------------------------------------------
# Translation tables: key -> {ru, en, es, zh}
# ----------------------------------------------------------------------------
TRANS = {
    # ------------------------------------------------ window & header
    "app_title": {
        "ru": "◈ Монитор каталогов",
        "en": "◈ Directory Monitor",
        "es": "◈ Monitor de directorios",
        "zh": "◈ 目录监控器",
    },
    "header_title": {
        "ru": "МОНИТОР КАТАЛОГОВ",
        "en": "DIRECTORY MONITOR",
        "es": "MONITOR DE DIRECTORIOS",
        "zh": "目录监控器",
    },
    "header_subtitle": {
        "ru": "отслеживание изменений по SHA-256",
        "en": "change tracking by SHA-256",
        "es": "seguimiento de cambios por SHA-256",
        "zh": "通过 SHA-256 跟踪文件变化",
    },
    # ------------------------------------------------ main window
    "lbl_directory": {
        "ru": "КАТАЛОГ ДЛЯ МОНИТОРИНГА",
        "en": "MONITORED DIRECTORY",
        "es": "DIRECTORIO A MONITOREAR",
        "zh": "监控目录",
    },
    "btn_browse": {
        "ru": "⌕  Обзор",
        "en": "⌕  Browse",
        "es": "⌕  Explorar",
        "zh": "⌕  浏览",
    },
    "btn_scan": {
        "ru": "⌕  Сканировать каталог",
        "en": "⌕  Scan directory",
        "es": "⌕  Escanear directorio",
        "zh": "⌕  扫描目录",
    },
    "btn_compare": {
        "ru": "⇄  Сравнить",
        "en": "⇄  Compare",
        "es": "⇄  Comparar",
        "zh": "⇄  比较",
    },
    "btn_history": {
        "ru": "⧗  История",
        "en": "⧗  History",
        "es": "⧗  Historial",
        "zh": "⧗  历史",
    },
    "btn_report": {
        "ru": "▤  Отчёт",
        "en": "▤  Report",
        "es": "▤  Informe",
        "zh": "▤  报告",
    },
    "btn_settings": {
        "ru": "⚙  Настройки",
        "en": "⚙  Settings",
        "es": "⚙  Configuración",
        "zh": "⚙  设置",
    },
    "btn_dirs": {
        "ru": "▦  Каталоги",
        "en": "▦  Directories",
        "es": "▦  Directorios",
        "zh": "▦  目录",
    },
    "tip_scan": {
        "ru": "Сохранить текущее состояние каталога как новый снимок",
        "en": "Save the current state of the directory as a new snapshot",
        "es": "Guardar el estado actual del directorio como una nueva instantánea",
        "zh": "将目录当前状态保存为新快照",
    },
    "tip_compare": {
        "ru": "Сравнить сохранённые снимки с текущим состоянием каталога",
        "en": "Compare saved snapshots against the current state of the directory",
        "es": "Comparar las instantáneas guardadas con el estado actual del directorio",
        "zh": "将已保存快照与目录当前状态进行比较",
    },
    "tip_history": {
        "ru": "Показать список сохранённых снимков этого каталога",
        "en": "Show the list of saved snapshots for this directory",
        "es": "Mostrar la lista de instantáneas guardadas de este directorio",
        "zh": "显示此目录已保存的快照列表",
    },
    "tip_report": {
        "ru": "Сформировать текстовый отчёт по последнему снимку",
        "en": "Build a text report from the latest snapshot",
        "es": "Generar un informe de texto a partir de la última instantánea",
        "zh": "根据最新快照生成文本报告",
    },
    "tip_dirs": {
        "ru": "Список всех каталогов, сканированных этой программой",
        "en": "List of every directory this program has scanned",
        "es": "Lista de todos los directorios escaneados por este programa",
        "zh": "此程序扫描过的所有目录列表",
    },
    "tip_settings": {
        "ru": "Тема, язык, хранение отчётов и глубина истории",
        "en": "Theme, language, snapshot storage and history depth",
        "es": "Tema, idioma, almacenamiento de instantáneas y profundidad del historial",
        "zh": "主题、语言、快照存储和历史深度",
    },
    "tip_save": {
        "ru": "Сохранить настройки и закрыть окно",
        "en": "Save the settings and close the window",
        "es": "Guardar la configuración y cerrar la ventana",
        "zh": "保存设置并关闭窗口",
    },
    "tip_cancel": {
        "ru": "Закрыть окно без сохранения",
        "en": "Close the window without saving",
        "es": "Cerrar la ventana sin guardar",
        "zh": "不保存并关闭窗口",
    },
    "tip_browse": {
        "ru": "Выбрать каталог для сканирования",
        "en": "Choose a directory to scan",
        "es": "Elegir un directorio para escanear",
        "zh": "选择要扫描的目录",
    },
    "tip_logs_dir": {
        "ru": "Выбрать каталог для хранения снимков",
        "en": "Choose the folder where snapshots are stored",
        "es": "Elegir la carpeta donde se guardan las instantáneas",
        "zh": "选择存储快照的文件夹",
    },
    "tip_open_explorer": {
        "ru": "Открыть каталог в проводнике",
        "en": "Open the directory in File Explorer",
        "es": "Abrir el directorio en el explorador de archivos",
        "zh": "在文件资源管理器中打开目录",
    },
    "tip_change_path": {
        "ru": "Изменить путь к этому каталогу",
        "en": "Change the path of this directory",
        "es": "Cambiar la ruta de este directorio",
        "zh": "更改此目录的路径",
    },
    "tip_remove_dir": {
        "ru": "Удалить каталог из списка (файлы не трогаются)",
        "en": "Remove the directory from the list (files are untouched)",
        "es": "Eliminar el directorio de la lista (los archivos no se tocan)",
        "zh": "从列表中移除目录（不改动文件）",
    },
    "dirs_title": {
        "ru": "СКАНИРОВАННЫЕ КАТАЛОГИ",
        "en": "SCANNED DIRECTORIES",
        "es": "DIRECTORIOS ESCANEADOS",
        "zh": "已扫描目录",
    },
    "dirs_empty": {
        "ru": "Пока нет сканированных каталогов",
        "en": "No scanned directories yet",
        "es": "Aún no hay directorios escaneados",
        "zh": "暂无已扫描目录",
    },
    "dirs_line": {
        "ru": "📂  {path}   —   сканов: {scans}, файлов: {files}, размер: {size}, последний скан: {last}, снимки: {storage}",
        "en": "📂  {path}   —   scans: {scans}, files: {files}, size: {size}, last scan: {last}, snapshots: {storage}",
        "es": "📂  {path}   —   escaneos: {scans}, archivos: {files}, tamaño: {size}, último escaneo: {last}, instantáneas: {storage}",
        "zh": "📂  {path}   —   扫描: {scans} 次, 文件: {files} 个, 大小: {size}, 最近扫描: {last}, 快照: {storage}",
    },
    "storage_where_in": {
        "ru": "в каталоге",
        "en": "in the directory",
        "es": "en el directorio",
        "zh": "在目录中",
    },
    "storage_where_beside": {
        "ru": "рядом с программой",
        "en": "next to the program",
        "es": "junto al programa",
        "zh": "在程序旁边",
    },
    "dirs_never": {
        "ru": "—",
        "en": "—",
        "es": "—",
        "zh": "—",
    },
    "dirs_legend": {
        "ru": "📂  открыть в проводнике    ✎  изменить путь    🗑  удалить из списка",
        "en": "📂  open in file manager    ✎  change path    🗑  remove from list",
        "es": "📂  abrir en el explorador    ✎  cambiar ruta    🗑  eliminar de la lista",
        "zh": "📂  在资源管理器中打开    ✎  更改路径    🗑  从列表中删除",
    },
    "confirm_remove_dir": {
        "ru": "Удалить каталог из списка?\n\n{path}",
        "en": "Remove the directory from the list?\n\n{path}",
        "es": "¿Eliminar el directorio de la lista?\n\n{path}",
        "zh": "从列表中删除该目录？\n\n{path}",
    },
    "confirm_remove_scans": {
        "ru": "Также удалить сохранённые снимки этого каталога?",
        "en": "Also delete this directory's saved snapshots?",
        "es": "¿Eliminar también los instantáneos guardados?",
        "zh": "同时删除该目录的快照吗？",
    },
    "err_open_dir": {
        "ru": "Не удалось открыть каталог: {error}",
        "en": "Could not open the directory: {error}",
        "es": "No se pudo abrir el directorio: {error}",
        "zh": "无法打开目录：{error}",
    },
    "status_dir_removed": {
        "ru": "каталог удалён из списка",
        "en": "directory removed from the list",
        "es": "directorio eliminado de la lista",
        "zh": "目录已从列表中删除",
    },
    "status_dir_renamed": {
        "ru": "путь обновлён",
        "en": "path updated",
        "es": "ruta actualizada",
        "zh": "路径已更新",
    },
    "btn_save": {
        "ru": "✔  Сохранить",
        "en": "✔  Save",
        "es": "✔  Guardar",
        "zh": "✔  保存",
    },
    "btn_cancel": {
        "ru": "✕  Отмена",
        "en": "✕  Cancel",
        "es": "✕  Cancelar",
        "zh": "✕  取消",
    },
    # ------------------------------------------------ status bar
    "status_directory": {
        "ru": "каталог: {path}",
        "en": "directory: {path}",
        "es": "directorio: {path}",
        "zh": "目录：{path}",
    },
    "status_ready": {
        "ru": "ГОТОВО",
        "en": "READY",
        "es": "LISTO",
        "zh": "就绪",
    },
    "status_error": {
        "ru": "ошибка",
        "en": "error",
        "es": "error",
        "zh": "错误",
    },
    "err_no_dir_status": {
        "ru": "ошибка · каталог не выбран",
        "en": "error · no directory selected",
        "es": "error · ningún directorio seleccionado",
        "zh": "错误 · 未选择目录",
    },
    "status_scanning": {
        "ru": "Сканирование… {percent}%",
        "en": "Scanning… {percent}%",
        "es": "Escaneando… {percent}%",
        "zh": "扫描中……{percent}%",
    },
    "scan_anim": {
        "ru": "{spinner} Сканирование [{bar}] {percent}%",
        "en": "{spinner} Scanning [{bar}] {percent}%",
        "es": "{spinner} Escaneando [{bar}] {percent}%",
        "zh": "{spinner} 扫描中 [{bar}] {percent}%",
    },
    "status_saved": {
        "ru": "Сохранено → {name}",
        "en": "Saved → {name}",
        "es": "Guardado → {name}",
        "zh": "已保存 → {name}",
    },
    "note_snapshot_added": {
        "ru": "✔ Новый снимок добавлен в историю",
        "en": "✔ New snapshot added to history",
        "es": "✔ Nueva instantánea añadida al historial",
        "zh": "✔ 新快照已添加到历史",
    },
    "settings_saved": {
        "ru": "настройки сохранены",
        "en": "settings saved",
        "es": "configuración guardada",
        "zh": "设置已保存",
    },
    "status_theme_saved": {
        "ru": "· тема: {name}",
        "en": "· theme: {name}",
        "es": "· tema: {name}",
        "zh": "· 主题：{name}",
    },
    "status_lang_saved": {
        "ru": "· язык: {name}",
        "en": "· language: {name}",
        "es": "· idioma: {name}",
        "zh": "· 语言：{name}",
    },
    # ------------------------------------------------ errors
    "err_title": {
        "ru": "Ошибка",
        "en": "Error",
        "es": "Error",
        "zh": "错误",
    },
    "err_no_dir": {
        "ru": "Пожалуйста, выберите каталог для мониторинга",
        "en": "Please select a directory to monitor",
        "es": "Por favor, seleccione un directorio para monitorizar",
        "zh": "请选择要监控的目录",
    },
    "err_create_monitor": {
        "ru": "Не удалось создать монитор: {error}",
        "en": "Could not create monitor: {error}",
        "es": "No se pudo crear el monitor: {error}",
        "zh": "无法创建监控器：{error}",
    },
    "err_save_config": {
        "ru": "Не удалось сохранить config.json:\n{error}",
        "en": "Could not save config.json:\n{error}",
        "es": "No se pudo guardar config.json:\n{error}",
        "zh": "无法保存 config.json：\n{error}",
    },
    "err_save_state": {
        "ru": "Не удалось сохранить состояние: {error}",
        "en": "Could not save state: {error}",
        "es": "No se pudo guardar el estado: {error}",
        "zh": "无法保存状态：{error}",
    },
    "err_compare": {
        "ru": "Не удалось сравнить состояния: {error}",
        "en": "Could not compare states: {error}",
        "es": "No se pudieron comparar los estados: {error}",
        "zh": "无法比较状态：{error}",
    },
    "err_history": {
        "ru": "Не удалось получить историю: {error}",
        "en": "Could not retrieve history: {error}",
        "es": "No se pudo obtener el historial: {error}",
        "zh": "无法获取历史：{error}",
    },
    "err_open_snapshot": {
        "ru": "Не удалось открыть снимок: {error}",
        "en": "Could not open snapshot: {error}",
        "es": "No se pudo abrir la instantánea: {error}",
        "zh": "无法打开快照：{error}",
    },
    "err_report": {
        "ru": "Не удалось сформировать отчёт: {error}",
        "en": "Could not build report: {error}",
        "es": "No se pudo generar el informe: {error}",
        "zh": "无法生成报告：{error}",
    },
    # ------------------------------------------------ settings window
    "settings_title": {
        "ru": "Настройки",
        "en": "Settings",
        "es": "Configuración",
        "zh": "设置",
    },
    "settings_logs_dir": {
        "ru": "МЕСТО ХРАНЕНИЯ СНИМКОВ И ОТЧЁТОВ",
        "en": "SNAPSHOT AND REPORT STORAGE LOCATION",
        "es": "UBICACIÓN DE ALMACÉN DE INSTANTÁNEAS E INFORMES",
        "zh": "快照和报告的存储位置",
    },
    "storage_in_scanned": {
        "ru": "В сканируемом каталоге (monitor_logs)",
        "en": "Inside the scanned directory (monitor_logs)",
        "es": "Dentro del directorio escaneado (monitor_logs)",
        "zh": "在扫描的目录中 (monitor_logs)",
    },
    "storage_next_to_binary": {
        "ru": "Рядом с программой",
        "en": "Next to the program",
        "es": "Junto al programa",
        "zh": "在程序旁边",
    },
    "storage_custom": {
        "ru": "Свой путь…",
        "en": "Custom path…",
        "es": "Ruta personalizada…",
        "zh": "自定义路径…",
    },
    "settings_theme": {
        "ru": "ТЕМА ОФОРМЛЕНИЯ",
        "en": "THEME",
        "es": "TEMA",
        "zh": "主题",
    },
    "settings_language": {
        "ru": "ЯЗЫК ИНТЕРФЕЙСА",
        "en": "INTERFACE LANGUAGE",
        "es": "IDIOMA DE LA INTERFAZ",
        "zh": "界面语言",
    },
    "settings_depth": {
        "ru": "ГЛУБИНА ХРАНЕНИЯ ОТЧЁТОВ",
        "en": "REPORT STORAGE DEPTH",
        "es": "PROFUNDIDAD DE ALMACENAMIENTO",
        "zh": "报告存储深度",
    },
    "settings_depth_hint": {
        "ru": "Сколько снимков хранить в истории. После этого количества\n"
              "самые старые будут удаляться автоматически.",
        "en": "How many snapshots to keep in history. Older ones are\n"
              "deleted automatically beyond this count.",
        "es": "Cuántas instantáneas guardar en el historial. Las más\n"
              "antiguas se eliminan automáticamente al superarlo.",
        "zh": "历史记录中保留的快照数量。\n超过此数量后最旧的将被自动删除。",
    },
    "err_depth_invalid": {
        "ru": "Глубина хранения должна быть целым числом (1 и больше).",
        "en": "Storage depth must be an integer (1 or more).",
        "es": "La profundidad debe ser un número entero (1 o más).",
        "zh": "存储深度必须是整数（1 或更大）。",
    },
    "status_pruned": {
        "ru": "🧹 Удалено старых снимков: {n}",
        "en": "🧹 Old snapshots removed: {n}",
        "es": "🧹 Instantáneas antiguas eliminadas: {n}",
        "zh": "🧹 已删除旧快照：{n}",
    },
    "settings_note": {
        "ru": "Тема, язык и глубина хранения применяются сразу.\n"
              "Каталог по умолчанию подставляется при запуске.",
        "en": "Theme, language and storage depth apply immediately.\n"
              "The default directory is pre-filled at startup.",
        "es": "El tema, el idioma y la profundidad se aplican de inmediato.\n"
              "El directorio predeterminado se completa al iniciar.",
        "zh": "主题、语言和存储深度立即生效。\n默认目录在启动时自动填入。",
    },
    # ------------------------------------------------ comparison
    "info_compare": {
        "ru": "Сравнение",
        "en": "Comparison",
        "es": "Comparación",
        "zh": "比较",
    },
    "no_snapshots": {
        "ru": "Нет сохранённых сканирований — сначала нажмите "
              "«⌕ Сканировать каталог».",
        "en": "No saved scans — first click «⌕ Scan directory».",
        "es": "No hay escaneos guardados — primero pulse "
              "«⌕ Escanear directorio».",
        "zh": "没有已保存的扫描——请先点击「⌕ 扫描目录」。",
    },
    "picker_title": {
        "ru": "Выбор сканирования для сравнения",
        "en": "Select scan to compare",
        "es": "Selección de escaneo para comparar",
        "zh": "选择要比较的扫描",
    },
    "picker_heading": {
        "ru": "С КАКИМ СКАНИРОВАНИЕМ СРАВНИТЬ?",
        "en": "COMPARE WITH WHICH SCAN?",
        "es": "¿CON QUÉ ESCaneo COMPARAR?",
        "zh": "与哪个扫描进行比较？",
    },
    "picker_hint": {
        "ru": "Двойной клик — начать сравнение с выбранным снимком.",
        "en": "Double-click to start the comparison with the selected snapshot.",
        "es": "Doble clic para comenzar la comparación con la instantánea seleccionada.",
        "zh": "双击即可开始与所选快照进行比较。",
    },
    "picker_latest": {
        "ru": "   ◈ последнее",
        "en": "   ◈ latest",
        "es": "   ◈ más reciente",
        "zh": "   ◈ 最新",
    },
    "cmp_banner": {
        "ru": "АНАЛИЗ ИЗМЕНЕНИЙ КАТАЛОГА",
        "en": "DIRECTORY CHANGE ANALYSIS",
        "es": "ANÁLISIS DE CAMBIOS DEL DIRECTORIO",
        "zh": "目录变化分析",
    },
    "cmp_no_history": {
        "ru": "Недостаточно истории для сравнения.",
        "en": "Not enough history to compare.",
        "es": "Historial insuficiente para comparar.",
        "zh": "历史不足，无法比较。",
    },
    "cmp_status_none": {
        "ru": "сравнение · нет предыдущего состояния",
        "en": "comparison · no previous state",
        "es": "comparación · sin estado anterior",
        "zh": "比较 · 没有先前的状态",
    },
    "cmp_added": {
        "ru": "добавлено",
        "en": "added",
        "es": "añadido",
        "zh": "已添加",
    },
    "cmp_removed": {
        "ru": "удалено",
        "en": "removed",
        "es": "eliminado",
        "zh": "已删除",
    },
    "cmp_modified": {
        "ru": "изменено",
        "en": "modified",
        "es": "modificado",
        "zh": "已修改",
    },
    "cmp_no_changes": {
        "ru": "Изменения не обнаружены.",
        "en": "No changes detected.",
        "es": "No se detectaron cambios.",
        "zh": "未检测到变化。",
    },
    "cmp_saved": {
        "ru": "✔ Текущее состояние сохранено в историю: [{name}]",
        "en": "✔ Current state saved to history: [{name}]",
        "es": "✔ Estado actual guardado en el historial: [{name}]",
        "zh": "✔ 当前状态已保存到历史：[{name}]",
    },
    "cmp_status": {
        "ru": "сравнение · {counts}",
        "en": "comparison · {counts}",
        "es": "comparación · {counts}",
        "zh": "比较 · {counts}",
    },
    "cmp_with": {
        "ru": " · с {source}",
        "en": " · with {source}",
        "es": " · con {source}",
        "zh": " · 与 {source}",
    },
    # ------------------------------------------------ history
    "hist_banner": {
        "ru": "СОХРАНЕННЫЕ СНИМКИ",
        "en": "SAVED SNAPSHOTS",
        "es": "INSTANTÁNEAS GUARDADAS",
        "zh": "已保存的快照",
    },
    "hist_empty": {
        "ru": "История отсутствует.",
        "en": "History is empty.",
        "es": "El historial está vacío.",
        "zh": "历史为空。",
    },
    "hist_status_empty": {
        "ru": "история · пусто",
        "en": "history · empty",
        "es": "historial · vacío",
        "zh": "历史 · 空",
    },
    "hist_hint": {
        "ru": "Кликните по снимку, чтобы просмотреть его содержимое.",
        "en": "Click a snapshot to view its contents.",
        "es": "Haga clic en una instantánea para ver su contenido.",
        "zh": "点击快照可查看其内容。",
    },
    "hist_status_count": {
        "ru": "история · снимков: {count}",
        "en": "history · snapshots: {count}",
        "es": "historial · instantáneas: {count}",
        "zh": "历史 · 快照数：{count}",
    },
    # ------------------------------------------------ snapshot viewer
    "snapshot_title": {
        "ru": "Снимок · {name}",
        "en": "Snapshot · {name}",
        "es": "Instantánea · {name}",
        "zh": "快照 · {name}",
    },
    "snapshot_banner": {
        "ru": "СНИМОК · {timestamp}",
        "en": "SNAPSHOT · {timestamp}",
        "es": "INSTANTÁNEA · {timestamp}",
        "zh": "快照 · {timestamp}",
    },
    "snapshot_files_total": {
        "ru": "файлов: {count} · суммарный размер: {size}",
        "en": "files: {count} · total size: {size}",
        "es": "archivos: {count} · tamaño total: {size}",
        "zh": "文件数：{count} · 总大小：{size}",
    },
    "snapshot_line": {
        "ru": "Снимок: {timestamp}",
        "en": "Snapshot: {timestamp}",
        "es": "Instantánea: {timestamp}",
        "zh": "快照：{timestamp}",
    },
    "snapshot_files_line": {
        "ru": "Файлов: {count} · размер: {size}",
        "en": "Files: {count} · size: {size}",
        "es": "Archivos: {count} · tamaño: {size}",
        "zh": "文件数：{count} · 大小：{size}",
    },
    "snapshot_diff": {
        "ru": "Сравнение с предыдущим: +{added} · -{removed} · ~{modified}",
        "en": "Comparison with previous: +{added} · -{removed} · ~{modified}",
        "es": "Comparación con la anterior: +{added} · -{removed} · ~{modified}",
        "zh": "与上一次比较：+{added} · -{removed} · ~{modified}",
    },
    "sec_removed": {
        "ru": "УДАЛЕНО ({count}) · SHA-256:",
        "en": "REMOVED ({count}) · SHA-256:",
        "es": "ELIMINADO ({count}) · SHA-256:",
        "zh": "已删除（{count}）· SHA-256：",
    },
    "sec_added": {
        "ru": "НОВЫЕ ФАЙЛЫ ({count}) · SHA-256:",
        "en": "NEW FILES ({count}) · SHA-256:",
        "es": "ARCHIVOS NUEVOS ({count}) · SHA-256:",
        "zh": "新文件（{count}）· SHA-256：",
    },
    "sec_modified": {
        "ru": "ИЗМЕНЁННЫЕ ФАЙЛЫ ({count}) · SHA-256:",
        "en": "MODIFIED FILES ({count}) · SHA-256:",
        "es": "ARCHIVOS MODIFICADOS ({count}) · SHA-256:",
        "zh": "已修改文件（{count}）· SHA-256：",
    },
    "sec_stable": {
        "ru": "БЕЗ ИЗМЕНЕНИЙ ({count}):",
        "en": "UNCHANGED ({count}):",
        "es": "SIN CAMBIOS ({count}):",
        "zh": "未变化（{count}）：",
    },
    "snapshot_empty": {
        "ru": "Снимок пуст.",
        "en": "Snapshot is empty.",
        "es": "La instantánea está vacía.",
        "zh": "快照为空。",
    },
    "snapshot_status": {
        "ru": "снимок · {timestamp} · файлов: {count}",
        "en": "snapshot · {timestamp} · files: {count}",
        "es": "instantánea · {timestamp} · archivos: {count}",
        "zh": "快照 · {timestamp} · 文件数：{count}",
    },
    # ------------------------------------------------ report
    "status_report_building": {
        "ru": "Формирование отчёта…",
        "en": "Building report…",
        "es": "Generando informe…",
        "zh": "正在生成报告……",
    },
    "report_banner": {
        "ru": "ОТЧЁТ ОБ ИЗМЕНЕНИЯХ КАТАЛОГА",
        "en": "DIRECTORY CHANGES REPORT",
        "es": "INFORME DE CAMBIOS DEL DIRECTORIO",
        "zh": "目录变化报告",
    },
    "report_no_history": {
        "ru": "История отсутствует — сначала нажмите "
              "«⌕ Сканировать каталог».",
        "en": "No history — first click «⌕ Scan directory».",
        "es": "Sin historial — primero pulse «⌕ Escanear directorio».",
        "zh": "没有历史——请先点击「⌕ 扫描目录」。",
    },
    "report_status_none": {
        "ru": "отчёт · нет истории",
        "en": "report · no history",
        "es": "informe · sin historial",
        "zh": "报告 · 无历史",
    },
    "report_status": {
        "ru": "отчёт · снимков: {count} · {file}",
        "en": "report · snapshots: {count} · {file}",
        "es": "informe · instantáneas: {count} · {file}",
        "zh": "报告 · 快照数：{count} · {file}",
    },
    "report_file_title": {
        "ru": "Отчёт об изменениях каталога",
        "en": "Directory Changes Report",
        "es": "Informe de cambios del directorio",
        "zh": "目录变化报告",
    },
    "report_file_directory": {
        "ru": "Каталог: {directory}",
        "en": "Directory: {directory}",
        "es": "Directorio: {directory}",
        "zh": "目录：{directory}",
    },
    "report_file_snapshots": {
        "ru": "Всего снимков: {count}",
        "en": "Total snapshots: {count}",
        "es": "Total de instantáneas: {count}",
        "zh": "快照总数：{count}",
    },
    "report_file_changes_at": {
        "ru": "Изменения на {timestamp} ({file}):",
        "en": "Changes at {timestamp} ({file}):",
        "es": "Cambios en {timestamp} ({file}):",
        "zh": "{timestamp} 的变化（{file}）：",
    },
    "report_file_added": {
        "ru": "Добавлено",
        "en": "Added",
        "es": "Añadido",
        "zh": "已添加",
    },
    "report_file_removed": {
        "ru": "Удалено",
        "en": "Removed",
        "es": "Eliminado",
        "zh": "已删除",
    },
    "report_file_modified": {
        "ru": "Изменено",
        "en": "Modified",
        "es": "Modificado",
        "zh": "已修改",
    },
    "report_file_count": {
        "ru": "{label}: {count} файлов (SHA-256)",
        "en": "{label}: {count} files (SHA-256)",
        "es": "{label}: {count} archivos (SHA-256)",
        "zh": "{label}：{count} 个文件（SHA-256）",
    },
    "report_file_no_changes": {
        "ru": "Без изменений",
        "en": "Unchanged",
        "es": "Sin cambios",
        "zh": "无变化",
    },
    "report_file_no_data": {
        "ru": "Нет данных для сравнения (всего один снимок)",
        "en": "No data to compare (only one snapshot)",
        "es": "Sin datos para comparar (solo una instantánea)",
        "zh": "没有可比较的数据（只有一个快照）",
    },
    "report_file_total": {
        "ru": "Итого:",
        "en": "Total:",
        "es": "Total:",
        "zh": "总计：",
    },
    "report_file_unique": {
        "ru": "Уникальных файлов: {count}",
        "en": "Unique files: {count}",
        "es": "Archivos únicos: {count}",
        "zh": "唯一文件数：{count}",
    },
    "report_file_avg": {
        "ru": "В среднем на снимок: {avg}",
        "en": "Average per snapshot: {avg}",
        "es": "Promedio por instantánea: {avg}",
        "zh": "每个快照平均：{avg}",
    },
    "report_summary": {
        "ru": "Снимков: {snapshots} · уникальных файлов: {unique} · "
              "в среднем на снимок: {avg}",
        "en": "Snapshots: {snapshots} · unique files: {unique} · "
              "average per snapshot: {avg}",
        "es": "Instantáneas: {snapshots} · archivos únicos: {unique} · "
              "promedio por instantánea: {avg}",
        "zh": "快照数：{snapshots} · 唯一文件数：{unique} · "
              "每快照平均：{avg}",
    },
    "report_total_line": {
        "ru": "ИТОГО: уникальных файлов — {unique}; "
              "в среднем на снимок — {avg} файлов.",
        "en": "TOTAL: unique files — {unique}; "
              "average per snapshot — {avg} files.",
        "es": "TOTAL: archivos únicos — {unique}; "
              "promedio por instantánea — {avg} archivos.",
        "zh": "总计：唯一文件数 — {unique}；每快照平均 — {avg} 个文件。",
    },
    # ------------------------------------------------ size units
    "unit_b": {
        "ru": "Б", "en": "B", "es": "B", "zh": "B",
    },
    "unit_kb": {
        "ru": "КБ", "en": "KB", "es": "KB", "zh": "KB",
    },
    "unit_mb": {
        "ru": "МБ", "en": "MB", "es": "MB", "zh": "MB",
    },
    "unit_gb": {
        "ru": "ГБ", "en": "GB", "es": "GB", "zh": "GB",
    },
    # ------------------------------------------------ theme names
    "theme_black": {
        "ru": "Чёрное зеркало",
        "en": "Black Mirror",
        "es": "Espejo Negro",
        "zh": "黑色镜面",
    },
    "theme_white": {
        "ru": "Белая",
        "en": "White",
        "es": "Blanco",
        "zh": "白色",
    },
    "theme_beige": {
        "ru": "Бежевая",
        "en": "Beige",
        "es": "Beige",
        "zh": "米色",
    },
    "theme_sunset": {
        "ru": "Тёплый закат",
        "en": "Warm Sunset",
        "es": "Atardecer Cálido",
        "zh": "温暖日落",
    },
}

# Internal (config-stored) theme name -> translation key
THEME_TRANS_KEY = {
    "Чёрное зеркало": "theme_black",
    "Белая": "theme_white",
    "Бежевая": "theme_beige",
    "Тёплый закат": "theme_sunset",
}
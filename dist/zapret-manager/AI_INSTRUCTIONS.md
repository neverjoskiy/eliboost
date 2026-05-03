# Инструкция для AI: Проект zapret-discord-youtube

## Назначение проекта

Обход DPI (Deep Packet Inspection) на Windows для разблокировки Discord, YouTube и других заблокированных ресурсов. Проект оборачивает [zapret](https://github.com/bol-van/zapret) в удобный TUI-интерфейс и Windows Service.

---

## Архитектура: общая схема

```
┌─────────────────────────────────────────────────────────────┐
│                        Пользователь                          │
│                    запускает main.py                         │
│                          или installer.bat                    │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                      main.py (TUI)                           │
│              Rich-интерфейс, меню, вызов логики              │
│                  (rich, subprocess, config)                  │
└─────────────────────┬───────────────────────────────────────┘
                      │
            ┌─────────┼─────────┐
            ▼         ▼         ▼
┌───────────────┐ ┌──────────┐ ┌─────────────┐
│service_logic  │ │updater   │ │diagnostics  │
│               │ │          │ │             │
│ - install     │ │- check   │ │ - BFE check │
│   service     │ │  updates │ │ - proxy     │
│ - remove      │ │- update  │ │ - TCP ts    │
│   service     │ │  ipset   │ │ - conflicts │
│ - status      │ │- hosts   │ │ - windivert │
│ - game filter │ │  update  │ │ - bin check │
│ - ipset mode  │ │          │ │ - VPN       │
└───────┬───────┘ └──────────┘ └──────┬──────┘
        │                             │
        ▼                             ▼
┌───────────────────┐     ┌─────────────────────────────┐
│   config.py       │     │   Windows Service Manager   │
│                   │     │   (sc create/delete/start)  │
│ - VERSION, MODE   │     │                             │
│ - AVAILABLE_MODES │     │   .config/start.bat         │
│ - build_winws_args│     │   → запускает bin/winws.exe │
│ - game_filter     │     │   с параметрами из MODE     │
│ - state.json save │     │                             │
└───────────────────┘     └─────────────┬───────────────┘
                                        │
                                        ▼
                              ┌─────────────────────┐
                              │     bin/            │
                              │  - winws.exe        │
                              │  - WinDivert64.sys  │
                              │  - *.bin (quic,     │
                              │    tls templates)   │
                              └─────────────────────┘
                                        │
                                        ▼
                              ┌─────────────────────┐
                              │     lists/          │
                              │  - list-general.txt │
                              │  - list-google.txt  │
                              │  - ipset-all.txt    │
                              │  - *-user.txt       │
                              │    (пользователь    │
                              │    добавляет свои)  │
                              └─────────────────────┘
```

---

## Структура файлов

```
project root/
├── main.py              # TUI-интерфейс (rich), точка входа для пользователя
├── config.py            # Конфигурация: версия, режимы, параметры winws
├── service_logic.py     # Логика управления Windows Service
├── updater.py           # Обновление ipset/hosts с GitHub
├── diagnostics.py       # Системная диагностика
├── build.py             # Сборка standalone exe через PyInstaller
├── installer.bat        # Установщик (проверка Python, pip, зависимости)
├── uninstall.bat        # Удаление всего
├── general.bat          # Старый интерфейс (bat-вариант)
├── bin/                 # Бинарники zapret
│   ├── winws.exe        # Главный исполняемый файл
│   ├── WinDivert64.sys  # Драйвер (вызывает антивирус)
│   └── *.bin            # QUIC/TLS шаблоны пакетов
├── lists/               # Списки доменов и IP
│   ├── list-general.txt     # Основные домены (discord, youtube и т.д.)
│   ├── list-google.txt      # Google-домены
│   ├── list-exclude.txt     # Исключения доменов
│   ├── list-general-user.txt   # Пользовательские домены
│   ├── list-exclude-user.txt   # Пользовательские исключения
│   ├── ipset-all.txt        # IP-подсети
│   └── ipset-exclude-user.txt  # Исключения IP
├── utils/
│   ├── targets.txt          # Сайты для тестирования
│   └── test zapret.ps1      # PowerShell-скрипт тестов
├── .service/            # Метаданные для GitHub updater
│   ├── version.txt
│   ├── ipset-service.txt
│   └── hosts
├── .github/             # GitHub workflows, issue templates
├── dist/                # PyInstaller output (не для git)
│   └── zapret-manager/
│       ├── zapret-manager.exe
│       ├── _internal/   # PyInstaller runtime + bin/
│       ├── lists/       # пользовательские списки
│       └── ...
└── dist-release/        # Чистая папка для пользователей (без исходников)
```

---

## Ключевые модули

### config.py — центр всего
- **VERSION**: текущая версия
- **AVAILABLE_MODES**: 19 режимов (general, FAKE TLS AUTO, ALT, ALT2... ALT11, SIMPLE FAKE и т.д.)
- **GITHUB_REPO**: репозиторий для обновлений (заменить на Flowseal/zapret-discord-youtube)
- **MODES**: dict с описанием каждого режима — содержит `windows[]` с аргументами для winws.exe
- **build_winws_args()**: собирает строку аргументов для winws, подставляет пути и параметры
- **get_base_dir()**: для PyInstaller (`sys.frozen`) возвращает папку exe, иначе папку скрипта
- **get_bin_path()**: для PyInstaller использует `sys._MEIPASS\bin`, иначе `BASE_DIR\bin`
- **state.json**: хранит game_filter_mode, check_updates_enabled в `.config/`

### build.py — сборка standalone exe
- **PyInstaller**: собирает `zapret-manager.exe` в режиме `--onedir`
- **bin/** и **.service/** встраиваются внутрь `_internal/` как read-only данные
- **lists/** и **utils/** копируются рядом с exe для редактирования пользователем
- **dist-release/**: чистая папка без `.py` исходников — для распространения пользователям
- Запуск: `python build.py` (требуется `pip install pyinstaller rich`)

### service_logic.py
- **install_service(mode)**: создаёт Windows Service через `sc create`, пишет `.config/start.bat`, запускает
- **remove_service()**: останавливает и удаляет сервис + WinDivert
- **get_status_info()**: проверяет статусы сервиса, WinDivert, процесса, файлов
- **set_game_filter(mode)**: all/tcp/udp/off — меняет порты для фильтрации игр
- **set_ipset_mode(mode)**: loaded/none/any — режим работы ipset списка

### updater.py
- **check_updates()**: читает version.txt с GitHub, сравнивает с локальной
- **update_ipset_list()**: скачивает ipset-service.txt → lists/ipset-all.txt
- **update_hosts_file()**: скачивает hosts → открывает блокнотом для ручного добавления

### diagnostics.py
- **run_diagnostics()**: 10 проверок — BFE, proxy, TCP timestamps, конфликты, WinDivert, DNS, hosts
- **fix_issues()**: включает TCP timestamps, чистит кэш Discord

### main.py (TUI интерфейс)
- **manage_domain_lists()**: меню `[D]` — управление списками доменов:
  - `add_domain_to_list(list_name, title)` — добавляет домен, чистит `http://`/`https://`/`www.`
  - `remove_domain_from_list(list_name, title)` — удаляет по номеру или имени домена
  - `view_domain_list(list_name, title)` — просмотр текущих записей с сортировкой
  - Списки: `list-general-user.txt` (обход) и `list-exclude-user.txt` (исключения)
- **install_service() / remove_service() / check_status()**: управление службой
- **set_game_filter() / set_ipset_mode()**: настройки фильтрации

---

## Как работает обход DPI

1. Пользователь выбирает режим (например "FAKE TLS AUTO ALT")
2. **install_service()** создаёт Windows Service, который запускает `.config/start.bat`
3. **start.bat** запускает `bin/winws.exe` с аргументами из `config.build_winws_args()`
4. **winws.exe** (часть zapret) использует **WinDivert64.sys** для перехвата трафика
5. На заблокированные пакеты отправляются фейковые/модифицированные пакеты, что обманывает DPI

**Режимы** отличаются способом обмана DPI:
- `general` — базовый
- `FAKE TLS AUTO` — фейковые TLS ClientHello
- `ALT` — альтернативные стратегии с фейковыми STUN/TLS пакетами
- Разные варианты — для разных провайдеров

---

## Важные соглашения

1. **Требуются admin-права** — main.py сам запрашивает через `ShellExecuteW ... runas`
2. **Windows Only** — код специфичен для Windows (sc, netsh, WinDivert)
3. **Кодировка**: `chcp 437` для корректной работы с кириллицей в cmd
4. **Python 3.8+** требуется, зависимость — только `rich`
5. **Антивирусы** — WinDivert64.sys вызывает ложные срабатывания, это нормально

---

## Как добавлять новые функции

### Добавить новый режим
В `config.py` → `AVAILABLE_MODES` добавить имя, в `MODES` добавить dict:
```python
"NEW_MODE": {
    "desc": "Description",
    "windows": [
        "--wf-tcp=80,443 --wf-udp=443",
        "--filter-tcp=443 --dpi-desync=fake --dpi-desync-repeats=6"
    ]
}
```

### Добавить пользовательский список
Просто создать файл в `lists/` с суффиксом `-user.txt` — он автоматически подхватится.

### Добавить проверку в диагностику
В `diagnostics.py` → `run_diagnostics()` добавить tuple `(name, check_func)`.

---

## Типичные задачи и где их делать

| Задача | Где |
|--------|-----|
| Добавить режим обхода | `config.py` — AVAILABLE_MODES + MODES |
| Изменить поведение сервиса | `service_logic.py` |
| Добавить обновление с GitHub | `updater.py` |
| Добавить проверку диагностики | `diagnostics.py` |
| Изменить UI/меню | `main.py` |
| Управление списками доменов | `main.py` — `manage_domain_lists()` |
| Собрать standalone exe | `python build.py` |
| Добавить зависимость | `installer.bat` + requirements |

---

## Потенциальные проблемы

1. **WinDivert конфликтует с GoodbyeDPI** — диагностика проверяет
2. **Антивирус удаляет WinDivert64.sys** — добавить в исключения
3. **Стратегии перестают работать** — это нормально, нужно пробовать другие режимы
4. **Discord web не работает** — обновить hosts файл через меню
5. **IPset mode = "none"** — означает пустой ipset (файл с 1 dummy IP)
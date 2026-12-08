# Конвертер конфигурации в XML — вариант 1

Инструмент командной строки читает файл на учебном конфигурационном языке и печатает XML в стандартный вывод. Синтаксические ошибки с номером строки и столбца выводятся в stderr; код завершения при ошибке — 1.

## Запуск

Требуется Python 3.10+ и библиотека Lark. Правила языка записаны отдельно в `src/config.lark`; `src/config_converter.py` загружает эту грамматику, разбирает текст библиотекой Lark, вычисляет константы и формирует XML.

Подготовка в Windows PowerShell (один раз):

```powershell
cd "C:\Users\Asus\Desktop\конфиг дз"
$python = "$env:USERPROFILE\AppData\Local\Programs\Python\Python312\python.exe"
& $python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Если Python установлен в другом месте, измените значение `$python`. При работе через локальный прокси к команде `pip install` можно добавить `--proxy http://127.0.0.1:10809`.

Запуск в Windows:

```powershell
.\run.bat
.\run.bat .\examples\laboratory.cfg
.\.venv\Scripts\python.exe .\src\main.py --input .\examples\web_service.cfg
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Без аргумента `run.bat` использует пример веб-сервиса и ждёт нажатия клавиши после вывода. Путь к своему файлу можно передать аргументом или перетащить файл на `run.bat`.

Подготовка и запуск в Linux/macOS:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
./run.sh examples/web_service.cfg
.venv/bin/python -m unittest discover -s tests -v
```

Для сохранения XML в файл: `.venv/bin/python src/main.py -i examples/laboratory.cfg > result.xml` (в Windows используйте `.\.venv\Scripts\python.exe` и PowerShell `Set-Content -Encoding utf8`).

## Поддерживаемый синтаксис

- Однострочный комментарий начинается с `*>`, многострочный заключён в `{` и `}`.
- Числа имеют вид `[+-]?\d+\.\d+`, строки — `@"текст"`.
- Имена состоят из латинских букв и `_`.
- Словарь имеет форму `table([имя = значение, ...])`. Вложенность не ограничена.
- Константа объявляется перед корневым словарём как `var имя = значение`; ссылка — `#(имя)`. Константы вычисляются в порядке объявления.
- Корневое значение — словарь. Его XML представление имеет элемент `<config>`; вложенные имена становятся тегами, строки и числа — текстом элементов.

Примеры в `examples/` описывают веб-сервис и лабораторный прибор. Тесты покрывают комментарии, числа, строки, вложенные словари, константы, XML экранирование и ошибки синтаксиса.

## Структура репозитория

- `src/config_converter.py` — вызов Lark, обработка констант и преобразование в XML.
- `src/config.lark` — формальная грамматика языка для Lark.
- `requirements.txt` — зависимость Lark.
- `src/main.py` — интерфейс командной строки.
- `tests/` — автоматические тесты.
- `examples/` — два примера конфигураций.
- `run.bat`, `run.sh` — сценарии запуска.

Коммиты оформляются в стиле Conventional Commits (`feat:`, `test:`, `docs:`).

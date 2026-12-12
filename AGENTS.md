# AGENTS.md

Instructions for AI coding agents working in `wao-farmbot`.

## Project Overview

`wao-farmbot` is a Python automation bot for *War and Order* (WAO) running on Android emulators (Docker/Redroid + ADB) using template/region matching via `screen-objects`.

### Directory Structure

- `src/` — Core bot application:
  - `main.py` — Entry point; launches an emulator instance, iterates available castles, runs `castle.grow()`, switches accounts, and releases DB locks.
  - `actions.py` — `Castle` class and in-game automation flows.
  - `castles.py` — SQLite (`data/castles.db`) persistence and multi-instance locking (`is_busy`).
  - `device.py` — Docker container lifecycle (`DOCKER_IMAGE`), `adb devices`, and `screen_objects.device_config(...)`.
  - `objects.py` — `ScreenObjectName` `Literal` type and `ScreenObject` registry loaded from `assets/`.
  - `paths.py` — Centralized filesystem paths and `.env` loading (`DOCKER_IMAGE`, `REDROID`, optional `WAO_APK`).
  - `logger.py` — File + console logger (`MyApp`) writing to `logs/<instance>-<timestamp>.log`.
  - `utils.py` — CLI argument parsing (`parse_instance`) and game startup helpers.
- `scripts/` — Standalone utility/maintenance scripts (`screencap.py`, `regions.py`, `objects.py`, `measure.py`, `swipe.py`, `create_instance.py`, `release_castles.py`, etc.).
- `assets/` — UI templates and region definitions (`samples/`, `regions/`, `objects.json`, `regions.json`).
- `data/` — Runtime data: `castles.db` (SQLite), `instances.json` (gitignored), `instances.example.json`.
- `tests/` — `pytest` suite (`test_castles.py`, `test_game_objects.py`).
- `logs/` — Runtime log files (gitignored).
- `run.ps1` — Windows PowerShell wrapper that runs `src/main.py` with auto-restart on non-zero exit codes.

## Dependencies & Commands

Runtime dependencies are listed in `requirements.txt`: `python-dotenv`, `screen-objects`, `pytest`, `tabulate`.

- **Install dependencies**:
  - Linux: `.venv/bin/pip install -r requirements.txt`
  - Windows: `.venv\Scripts\pip.exe install -r requirements.txt`
- **Run tests** (must include project root on `PYTHONPATH`):
  - `.venv/bin/python -m pytest`
  - Note: `pytest` alone without `python -m` or `PYTHONPATH=.` fails with `ModuleNotFoundError: No module named 'src'`.
- **Run the bot**:
  - Windows PowerShell: `.\run.ps1 -Instance <instance_name>`
  - Linux / direct: `PYTHONPATH=. .venv/bin/python -u src/main.py <instance_name>`
- **Build / Lint**: No build step, linter, or formatter config is present in the repository.

## Coding Conventions

- **Formatting (`.editorconfig`)**:
  - UTF-8 encoding, 4-space indentation for Python (`2` spaces for `*.json`), LF line endings (`CRLF` for `*.ps1`), final newline, trim trailing whitespace.
- **Imports & Paths**:
  - Use absolute imports from `src.*` (e.g., `from src.paths import CASTLES_DB_PATH`).
  - Reference project files and directories through `src/paths.py` constants rather than hardcoding paths.
- **Typing & Logging**:
  - Use Python type annotations (`str | None`, `dict[str, Any]`, `Literal`, `TYPE_CHECKING` for circular imports).
  - Use `from src.logger import logger` instead of `print()` in `src/` modules.
- **Diagnostic screenshots**:
  - In `src/`, use `screencap(message)` from `src.utils` so screenshots are saved in `logs/` with the active instance name and timestamp. The helper reads the instance name from `src.device`.
  - `log_raise()` already captures a screenshot; don't add a second capture immediately before calling it.

## Architecture, Constraints & Pitfalls

- **`.env` requirement at import time**: `src/paths.py` calls `load_dotenv()` and raises `ValueError` at import time if `DOCKER_IMAGE` or `REDROID` are not set in `.env`.
- **`ScreenObjectName` sync**: `tests/test_game_objects.py::test_data_names_contains_literal` asserts exact equality between `ScreenObjectName` in `src/objects.py` and keys in `objects` loaded from `assets/`. Whenever adding or removing UI objects/assets, update `ScreenObjectName` to match.
- **SQLite concurrency**: Multiple bot instances share `data/castles.db`. Always use `_connect()` in `src/castles.py` (`timeout=30`, `PRAGMA busy_timeout = 30000`) and ensure `release(castle_name)` is called in `try...finally` / `except` blocks so castles do not remain stuck with `is_busy = 1`.
- **Process restart behavior**: `run.ps1` restarts `src/main.py` after `RestartDelaySeconds` (default `5`) on any non-zero exit code except `130` / `-1073741510` (Ctrl+C / `SIGINT`).

## Git & Security Rules

- **Never commit** `.env`, `data/instances.json`, `logs/`, `.venv/`, `__pycache__/`, or ad-hoc `screen-*.png` screenshots.
- **Avoid unintended state changes**: Do not modify `data/castles.db` or `assets/` unless the task explicitly requires it.
- **Secrets**: Never read, log, or expose values from `.env` or account credentials stored in `data/castles.db`.

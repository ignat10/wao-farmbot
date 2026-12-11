# wao-farmbot

An automation bot for *War and Order* (WAO) running on Android emulators (Docker/Redroid + ADB) using template and region matching via `screen-objects`.

## Project Structure

- `src/` — Core bot application:
  - `main.py` — Entry point; launches an emulator instance, iterates available castles, runs `castle.grow()`, switches accounts, and releases DB locks.
  - `actions.py` — `Castle` class and in-game automation flows.
  - `castles.py` — SQLite (`data/castles.db`) persistence and multi-instance locking (`is_busy`).
  - `device.py` — Docker container lifecycle (`DOCKER_IMAGE`), `adb devices`, and `screen_objects` configuration.
  - `objects.py` — `ScreenObjectName` type definition and template/region loading from `assets/`.
  - `paths.py` — Centralized filesystem paths and `.env` loading.
  - `logger.py` — Console and file logger writing to `logs/<instance>-<timestamp>.log`.
  - `utils.py` — CLI argument parsing and game startup helpers.
- `scripts/` — Standalone utility and maintenance scripts (`screencap.py`, `regions.py`, `objects.py`, `measure.py`, `swipe.py`, `create_instance.py`, `release_castles.py`, etc.).
- `assets/` — UI templates and region definitions (`samples/`, `regions/`, `objects.json`, `regions.json`).
- `data/` — Runtime data (`castles.db`, `instances.json`, and `instances.example.json`).
- `tests/` — `pytest` test suite.
- `logs/` — Runtime log files.
- `run.ps1` — Windows PowerShell wrapper that runs `src/main.py` with auto-restart on non-zero exit codes.

## Installation

Create a virtual environment and install dependencies from `requirements.txt`:

**Linux:**
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

**Windows:**
```powershell
python -m venv .venv
.venv\Scripts\pip.exe install -r requirements.txt
```

## Configuration

1. Create a `.env` file in the project root with the required variables:
   - `DOCKER_IMAGE` — Emulator Docker image name/path.
   - `REDROID` — Path to the Redroid directory.
   - `WAO_APK` *(optional)* — Path to the game APK file.
2. Copy `data/instances.example.json` to `data/instances.json` and map instance names to their ADB serials:
   ```json
   {
     "example-instance-1": "emulator-5554",
     "example-instance-2": "emulator-5556"
   }
   ```

## Usage

The primary way to run the bot is directly via `src/main.py` with the project root on `PYTHONPATH`:

**Linux:**
```bash
PYTHONPATH=. .venv/bin/python -u src/main.py <instance_name>
```

**Windows (PowerShell):**
```powershell
$env:PYTHONPATH = "."
.venv\Scripts\python.exe -u src\main.py <instance_name>
```

On Windows, you can also use `run.ps1` for automatic restarts on failure:
```powershell
.\run.ps1 -Instance <instance_name>
```

## Tests

Run the test suite using `python -m pytest` so the project root is included on `PYTHONPATH`:

```bash
.venv/bin/python -m pytest
```

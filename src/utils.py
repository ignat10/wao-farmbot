from argparse import ArgumentParser
from datetime import datetime
from pathlib import Path
from typing import NoReturn

from screen_objects import screenshot, start_app

from src import device
from src.paths import LOGS_DIR


def screencap(message: str) -> Path:
    """Save a screenshot in logs with the instance, message, and timestamp in its filename."""
    instance_name = device.instance_name
    if instance_name is None:
        raise RuntimeError("Cannot save screenshot before an emulator instance is launched.")

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%H:%M:%S")
    screenshot_path = LOGS_DIR / f"{instance_name}-{message}-{timestamp}.png"
    screenshot(screenshot_path)
    return screenshot_path


def log_raise(msg: str) -> NoReturn:
    screenshot_path = screencap(msg)
    raise RuntimeError(f"{msg} Check {screenshot_path} for more details.")


def parse_instance() -> str:
    parser = ArgumentParser()
    parser.add_argument("instance", help="LDPlayer instance name")
    instance = parser.parse_args().instance
    assert instance is not None, f"required instance name"
    assert isinstance(instance, str)
    return instance


def start_game() -> None:
    start_app()

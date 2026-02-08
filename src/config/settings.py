"""Game settings and configuration."""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional
import yaml


@dataclass
class GameSettings:
    """Game configuration settings."""
    font_path: Optional[str] = None
    vsync: bool = True
    save_dir: str = "saves/"


def load_settings(settings_path: str = "settings.yaml") -> GameSettings:
    """
    Load settings from YAML file.

    Args:
        settings_path: Path to settings YAML file

    Returns:
        GameSettings instance with loaded or default values
    """
    settings_file = Path(settings_path)

    if not settings_file.exists():
        return GameSettings()

    try:
        with open(settings_file, "r") as f:
            data = yaml.safe_load(f)
            if data is None:
                return GameSettings()
            return GameSettings(
                font_path=data.get("font_path"),
                vsync=data.get("vsync", True),
                save_dir=data.get("save_dir", "saves/"),
            )
    except Exception as e:
        print(f"Warning: Failed to load settings from {settings_path}: {e}")
        return GameSettings()

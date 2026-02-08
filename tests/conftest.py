"""Shared test fixtures."""

from pathlib import Path

import pytest


@pytest.fixture(scope="session", autouse=True)
def load_data_registry():
    """Load game data once for the entire test session."""
    from src.data.registry import DataRegistry

    reg = DataRegistry()
    reg.load_all(Path("data"))
    return reg


@pytest.fixture
def registry(load_data_registry):
    """Provide a loaded DataRegistry."""
    return load_data_registry


@pytest.fixture
def hooks():
    """Provide a fresh HookSystem."""
    from src.engine.hooks import HookSystem

    return HookSystem()


@pytest.fixture
def player():
    """Create a test player with standard Marine loadout."""
    from src.entities.player import Player

    return Player(
        prototype_id="player",
        name="TestMarine",
        sprite_char="@",
        sprite_color=(255, 255, 255),
        hp=50,
        max_hp=50,
        armor=0,
        to_hit=0,
        accuracy=0,
        speed=100,
    )


@pytest.fixture
def level_with_player(registry, hooks, player):
    """Create a level 1 with player placed via LevelManager."""
    from src.systems.level_manager import LevelManager

    lm = LevelManager(registry=registry, hooks=hooks)
    level = lm.start_new_game(player)
    return level, player, lm

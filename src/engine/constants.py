"""Game constants, enums, and color definitions."""

from enum import IntEnum
from typing import Dict, Tuple

# Screen dimensions
SCREEN_WIDTH = 80
SCREEN_HEIGHT = 25

# Game title
TITLE = "DoomRL"

# Color palette - VGA/DoomRL 16-color palette
BLACK = (0, 0, 0)
DARKGRAY = (128, 128, 128)
LIGHTGRAY = (192, 192, 192)
WHITE = (255, 255, 255)
DARKRED = (128, 0, 0)
LIGHTRED = (255, 0, 0)
BROWN = (128, 64, 0)
YELLOW = (255, 255, 0)
DARKGREEN = (0, 128, 0)
LIGHTGREEN = (0, 255, 0)
DARKCYAN = (0, 128, 128)
LIGHTCYAN = (0, 255, 255)
DARKBLUE = (0, 0, 128)
LIGHTBLUE = (0, 0, 255)
MAGENTA = (128, 0, 128)
LIGHTMAGENTA = (255, 0, 255)

# Color map for YAML/data-driven access
COLOR_MAP: Dict[str, Tuple[int, int, int]] = {
    "black": BLACK,
    "darkgray": DARKGRAY,
    "lightgray": LIGHTGRAY,
    "white": WHITE,
    "darkred": DARKRED,
    "lightred": LIGHTRED,
    "brown": BROWN,
    "yellow": YELLOW,
    "darkgreen": DARKGREEN,
    "lightgreen": LIGHTGREEN,
    "darkcyan": DARKCYAN,
    "lightcyan": LIGHTCYAN,
    "darkblue": DARKBLUE,
    "lightblue": LIGHTBLUE,
    "magenta": MAGENTA,
    "lightmagenta": LIGHTMAGENTA,
}


class DamageType(IntEnum):
    """Types of damage in the game."""
    BULLET = 0
    SHRAPNEL = 1
    MELEE = 2
    FIRE = 3
    ACID = 4
    PLASMA = 5


class ItemType(IntEnum):
    """Types of items in the game."""
    RANGED = 0
    MELEE = 1
    ARMOR = 2
    AMMO = 3
    CONSUMABLE = 4
    BOOTS = 5


class EquipSlot(IntEnum):
    """Equipment slots for items."""
    WEAPON = 0
    ARMOR = 1
    BOOTS = 2
    PREPARED1 = 3
    PREPARED2 = 4


# Tile characters (ASCII)
TILES: Dict[str, str] = {
    "FLOOR": ".",
    "WALL": "#",
    "DOOR": "+",
    "OPEN_DOOR": "/",
    "STAIRS_DOWN": ">",
    "STAIRS_UP": "<",
    "WATER": "~",
    "LAVA": "~",
    "ACID": "~",
}

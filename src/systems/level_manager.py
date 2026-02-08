"""Level progression manager — handles new game, stair descent, and narrative messages."""

from pathlib import Path
from typing import Optional, TYPE_CHECKING

import yaml

if TYPE_CHECKING:
    from ..entities.player import Player
    from ..entities.item import Item
    from ..map.level import Level
    from ..data.registry import DataRegistry
    from ..engine.hooks import HookSystem

from ..engine.hooks import HookType
from ..map.generator import generate_level
from ..entities.being import Being
from ..entities.item import Item
from ..entities.player import Player
from ..engine.constants import EquipSlot


class LevelManager:
    """
    Manages level transitions and the full 25-level dungeon progression.

    Handles:
    - Starting a new game with Marine loadout
    - Descending stairs to generate new levels
    - Narrative level-enter messages matching original DoomRL
    """

    def __init__(self, registry: 'DataRegistry', hooks: 'HookSystem'):
        """
        Initialize level manager.

        Args:
            registry: Data registry for entity creation
            hooks: Hook system for event dispatch
        """
        self.registry = registry
        self.hooks = hooks
        self.current_level: Optional['Level'] = None
        self.current_level_number: int = 0
        self.max_level: int = 25
        self._messages = self._load_messages()

    def _load_messages(self) -> dict:
        """Load narrative messages from YAML."""
        messages_path = Path('data/messages.yaml')
        if messages_path.exists():
            with open(messages_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        return {
            'level_messages': {
                'phobos': "He entered level {level} of the Phobos base.",
                'deimos': "He entered level {level} of Deimos base.",
                'hell': "He entered level {level} of Hell.",
                'final': "He entered the final level of Hell.",
            },
            'level_ranges': {
                'phobos': [1, 8],
                'deimos': [9, 16],
                'hell': [17, 24],
                'final': [25, 25],
            }
        }

    def start_new_game(self, player: 'Player') -> 'Level':
        """
        Start a new game on level 1.

        Creates level 1, places player with starting Marine equipment.

        Args:
            player: Player character

        Returns:
            Generated level 1
        """
        self.current_level_number = 1

        # Generate level 1
        level = generate_level(80, 22, 1, self.registry)
        self.current_level = level

        # Place player at start position
        start_x, start_y = level.player_start or (5, 5)
        level.add_being(player, start_x, start_y)
        player.position = (start_x, start_y)
        player.current_dungeon_level = 1
        player.deepest_level = 1

        # Give starting equipment (Phase 1 Marine loadout)
        self._give_starting_equipment(player)

        # Update FOV
        level.update_fov(player.position)

        # Dispatch ON_ENTER_LEVEL hook
        self.hooks.dispatch(HookType.ON_ENTER_LEVEL, player)

        return level

    def _give_starting_equipment(self, player: 'Player') -> None:
        """Give player starting Marine equipment."""
        # Pistol (equipped)
        try:
            pistol_data = self.registry.get_item('pistol')
            pistol = Item.from_data(pistol_data)
            player.equipment['weapon'] = pistol
        except KeyError:
            pass

        # Green armor (equipped)
        try:
            armor_data = self.registry.get_item('green_armor')
            armor = Item.from_data(armor_data)
            player.equipment['armor'] = armor
        except KeyError:
            pass

        # Combat knife (inventory)
        try:
            knife_data = self.registry.get_item('combat_knife')
            knife = Item.from_data(knife_data)
            player.add_to_inventory(knife)
        except KeyError:
            pass

        # 10mm ammo x24 (inventory)
        try:
            ammo_data = self.registry.get_item('10mm_ammo')
            ammo = Item.from_data(ammo_data)
            ammo.stack_count = 24
            player.add_to_inventory(ammo)
        except KeyError:
            pass

    def descend_stairs(self, player: 'Player') -> Optional['Level']:
        """
        Descend to the next dungeon level.

        Args:
            player: Player character

        Returns:
            New level, or None if can't descend
        """
        if self.current_level is None:
            return None

        # Check player is on stairs_down position
        if self.current_level.stairs_down_pos is None:
            return None

        px, py = player.position
        sx, sy = self.current_level.stairs_down_pos
        if px != sx or py != sy:
            return None

        # Check if at max level
        if self.current_level_number >= self.max_level:
            # Victory condition (future)
            return None

        # Dispatch ON_EXIT_LEVEL hook
        self.hooks.dispatch(HookType.ON_EXIT_LEVEL, player)

        # Remove player from old level
        self.current_level.remove_being(player)

        # Generate new level
        self.current_level_number += 1
        level = generate_level(80, 22, self.current_level_number, self.registry)
        self.current_level = level

        # Place player at stairs_up position (or player_start)
        start_pos = level.stairs_up_pos or level.player_start or (5, 5)
        start_x, start_y = start_pos
        level.add_being(player, start_x, start_y)
        player.position = (start_x, start_y)

        # Update player progress
        player.current_dungeon_level = self.current_level_number
        if self.current_level_number > player.deepest_level:
            player.deepest_level = self.current_level_number

        # Update FOV
        level.update_fov(player.position)

        # Dispatch ON_ENTER_LEVEL hook
        self.hooks.dispatch(HookType.ON_ENTER_LEVEL, player)

        return level

    def get_level_message(self, level_number: int) -> str:
        """
        Get narrative message for a dungeon level.

        Args:
            level_number: Dungeon level (1-25)

        Returns:
            Narrative message string
        """
        ranges = self._messages.get('level_ranges', {})
        messages = self._messages.get('level_messages', {})

        for region, (low, high) in ranges.items():
            if low <= level_number <= high:
                template = messages.get(region, "He entered level {level}.")
                return template.format(level=level_number)

        return f"He entered level {level_number}."

    def get_location_name(self, level_number: int) -> str:
        """Get location name for a dungeon level (for death messages)."""
        ranges = self._messages.get('level_ranges', {})
        for region, (low, high) in ranges.items():
            if low <= level_number <= high:
                return region.capitalize()
        return "the dungeon"

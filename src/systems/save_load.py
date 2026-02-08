"""Save/load system with single-slot permadeath and crash recovery.

JSON-based serialization of complete game state. Save file is deleted
on load to enforce permadeath (no save scumming). Crash recovery
auto-save preserves state on exception.
"""

import json
import os
import tempfile
from pathlib import Path
from typing import Optional, Dict, Any, List, Tuple

from ..entities.thing import Thing
from ..entities.being import Being
from ..entities.player import Player
from ..entities.item import Item
from ..engine.constants import ItemType, DamageType


SAVE_VERSION = "1.0.0"


class IncompatibleSaveError(Exception):
    """Raised when save file version is incompatible."""
    pass


# Migration registry: list of (from_version, to_version, migrate_fn)
# Empty for 1.0.0 — infrastructure ready for future phases.
MIGRATIONS: List[Tuple[str, str, Any]] = []


class SaveSystem:
    """
    JSON-based save/load with single slot and permadeath.

    Save file is deleted on load (permadeath enforced).
    Crash recovery writes to a separate file.
    """

    def __init__(self, save_dir: Optional[Path] = None):
        """
        Initialize save system.

        Args:
            save_dir: Directory for save files (default: saves/)
        """
        self.save_dir = save_dir or Path("saves")
        self.save_file = self.save_dir / "save.json"
        self.crash_save_file = self.save_dir / "crash_save.json"

    def save_game(self, game_state: dict) -> bool:
        """
        Save complete game state to JSON.

        Writes atomically: temp file then rename.

        Args:
            game_state: Complete game state dict

        Returns:
            True on success
        """
        try:
            self.save_dir.mkdir(parents=True, exist_ok=True)

            # Ensure version is set
            if 'version' not in game_state:
                game_state['version'] = SAVE_VERSION

            # Atomic write: temp file then rename
            fd, tmp_path = tempfile.mkstemp(
                dir=str(self.save_dir), suffix='.tmp'
            )
            try:
                with os.fdopen(fd, 'w', encoding='utf-8') as f:
                    json.dump(game_state, f, indent=2, default=str)
                os.replace(tmp_path, str(self.save_file))
            except Exception:
                # Clean up temp file on failure
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass
                raise

            return True
        except Exception:
            return False

    def load_game(self) -> Optional[dict]:
        """
        Load game state and delete save file (permadeath).

        Returns:
            Game state dict, or None if no save
        """
        if not self.has_save():
            return None

        try:
            with open(self.save_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Migrate if needed
            data = self.migrate_save(data)

            # Delete save file (permadeath)
            self.save_file.unlink()

            return data
        except (json.JSONDecodeError, IncompatibleSaveError):
            return None

    def migrate_save(self, data: dict) -> dict:
        """
        Version migration pipeline.

        Args:
            data: Save data dict

        Returns:
            Migrated data dict

        Raises:
            IncompatibleSaveError: If save version is incompatible
        """
        version = data.get('version', '1.0.0')

        # Check compatibility
        if not self.is_save_compatible(version):
            raise IncompatibleSaveError(
                f"Save version {version} is incompatible with {SAVE_VERSION}"
            )

        # Apply migrations sequentially
        current_version = version
        for from_ver, to_ver, migrate_fn in MIGRATIONS:
            if current_version == from_ver:
                data = migrate_fn(data)
                data['version'] = to_ver
                current_version = to_ver

        # Ensure version is current
        data['version'] = SAVE_VERSION
        return data

    def is_save_compatible(self, version: str) -> bool:
        """
        Check if save version is compatible.

        Same major version = compatible (migrations handle differences).
        Different major version = incompatible.

        Args:
            version: Save file version string

        Returns:
            True if compatible
        """
        save_major = version.split('.')[0]
        current_major = SAVE_VERSION.split('.')[0]
        return save_major == current_major

    def has_save(self) -> bool:
        """Check if save file exists."""
        return self.save_file.exists()

    def crash_save(self, game_state: dict) -> bool:
        """
        Emergency save on crash (does not delete existing save).

        Args:
            game_state: Complete game state dict

        Returns:
            True on success
        """
        try:
            self.save_dir.mkdir(parents=True, exist_ok=True)
            if 'version' not in game_state:
                game_state['version'] = SAVE_VERSION

            with open(self.crash_save_file, 'w', encoding='utf-8') as f:
                json.dump(game_state, f, indent=2, default=str)
            return True
        except Exception:
            return False

    def has_crash_save(self) -> bool:
        """Check if crash save exists."""
        return self.crash_save_file.exists()

    def load_crash_save(self) -> Optional[dict]:
        """
        Load crash save and delete it.

        Returns:
            Game state dict, or None if no crash save
        """
        if not self.has_crash_save():
            return None

        try:
            with open(self.crash_save_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            data = self.migrate_save(data)
            self.crash_save_file.unlink()
            return data
        except (json.JSONDecodeError, IncompatibleSaveError):
            return None

    def delete_save(self) -> None:
        """Remove save file."""
        if self.save_file.exists():
            self.save_file.unlink()

    def delete_crash_save(self) -> None:
        """Remove crash save file."""
        if self.crash_save_file.exists():
            self.crash_save_file.unlink()

    # --- Serialization helpers ---

    @staticmethod
    def serialize_item(item: Item) -> dict:
        """Serialize an Item to a dict."""
        return {
            'id': item.id,
            'prototype_id': item.prototype_id,
            'name': item.name,
            'position': list(item.position),
            'hp': item.hp,
            'max_hp': item.max_hp,
            'armor': item.armor,
            'sprite_char': item.sprite_char,
            'sprite_color': list(item.sprite_color),
            'item_type': item.item_type.value,
            'damage_dice': item.damage_dice,
            'damage_type': item.damage_type.value,
            'ammo_type': item.ammo_type,
            'ammo_current': item.ammo_current,
            'ammo_max': item.ammo_max,
            'accuracy_bonus': item.accuracy_bonus,
            'fire_time': item.fire_time,
            'reload_time': item.reload_time,
            'range': item.range,
            'radius': item.radius,
            'armor_value': item.armor_value,
            'armor_durability': item.armor_durability,
            'armor_max_durability': item.armor_max_durability,
            'protection': item.protection,
            'missile_char': item.missile_char,
            'missile_color': list(item.missile_color),
            'stackable': item.stackable,
            'stack_count': item.stack_count,
        }

    @staticmethod
    def deserialize_item(data: dict) -> Item:
        """Deserialize an Item from a dict."""
        return Item(
            id=data.get('id', ''),
            prototype_id=data.get('prototype_id', ''),
            name=data.get('name', ''),
            position=tuple(data.get('position', [0, 0])),
            hp=data.get('hp', 0),
            max_hp=data.get('max_hp', 0),
            armor=data.get('armor', 0),
            sprite_char=data.get('sprite_char', '?'),
            sprite_color=tuple(data.get('sprite_color', [255, 255, 255])),
            item_type=ItemType(data.get('item_type', 0)),
            damage_dice=data.get('damage_dice'),
            damage_type=DamageType(data.get('damage_type', 0)),
            ammo_type=data.get('ammo_type'),
            ammo_current=data.get('ammo_current', 0),
            ammo_max=data.get('ammo_max', 0),
            accuracy_bonus=data.get('accuracy_bonus', 0),
            fire_time=data.get('fire_time', 100),
            reload_time=data.get('reload_time', 100),
            range=data.get('range', 0),
            radius=data.get('radius', 0),
            armor_value=data.get('armor_value', 0),
            armor_durability=data.get('armor_durability', 0),
            armor_max_durability=data.get('armor_max_durability', 0),
            protection=data.get('protection', {}),
            missile_char=data.get('missile_char', '-'),
            missile_color=tuple(data.get('missile_color', [255, 255, 255])),
            stackable=data.get('stackable', False),
            stack_count=data.get('stack_count', 1),
        )

    @staticmethod
    def serialize_being(being: Being) -> dict:
        """Serialize a Being to a dict."""
        return {
            'id': being.id,
            'prototype_id': being.prototype_id,
            'name': being.name,
            'position': list(being.position),
            'hp': being.hp,
            'max_hp': being.max_hp,
            'armor': being.armor,
            'sprite_char': being.sprite_char,
            'sprite_color': list(being.sprite_color),
            'speed': being.speed,
            'accuracy': being.accuracy,
            'strength': being.strength,
            'to_hit': being.to_hit,
            'vision_range': being.vision_range,
            'natural_weapon': being.natural_weapon,
            'ai_type': being.ai_type,
            'xp_value': being.xp_value,
            'min_level': being.min_level,
            'max_level': being.max_level,
            'resistances': being.resistances,
            'dead': being.dead,
            'inventory': [SaveSystem.serialize_item(i) for i in being.inventory],
        }

    @staticmethod
    def deserialize_being(data: dict) -> Being:
        """Deserialize a Being from a dict."""
        being = Being(
            id=data.get('id', ''),
            prototype_id=data.get('prototype_id', ''),
            name=data.get('name', ''),
            position=tuple(data.get('position', [0, 0])),
            hp=data.get('hp', 0),
            max_hp=data.get('max_hp', 0),
            armor=data.get('armor', 0),
            sprite_char=data.get('sprite_char', '?'),
            sprite_color=tuple(data.get('sprite_color', [255, 255, 255])),
            speed=data.get('speed', 100),
            accuracy=data.get('accuracy', 0),
            strength=data.get('strength', 0),
            to_hit=data.get('to_hit', 0),
            vision_range=data.get('vision_range', 8),
            natural_weapon=data.get('natural_weapon'),
            ai_type=data.get('ai_type', 'none'),
            xp_value=data.get('xp_value', 0),
            min_level=data.get('min_level', 0),
            max_level=data.get('max_level', 25),
            resistances=data.get('resistances', {}),
            dead=data.get('dead', False),
        )
        # Restore inventory
        for item_data in data.get('inventory', []):
            being.inventory.append(SaveSystem.deserialize_item(item_data))
        return being

    @staticmethod
    def serialize_player(player: Player) -> dict:
        """Serialize a Player to a dict."""
        # Start with being serialization
        data = SaveSystem.serialize_being(player)
        # Add player-specific fields
        data['experience'] = player.experience
        data['player_level'] = player.player_level
        data['kills'] = player.kills
        data['damage_dealt'] = player.damage_dealt
        data['damage_taken'] = player.damage_taken
        data['turns_played'] = player.turns_played
        data['current_dungeon_level'] = player.current_dungeon_level
        data['deepest_level'] = player.deepest_level
        # Equipment (serialize each equipped item)
        equipment = {}
        for slot, item in player.equipment.items():
            if item is not None:
                equipment[slot] = SaveSystem.serialize_item(item)
            else:
                equipment[slot] = None
        data['equipment'] = equipment
        return data

    @staticmethod
    def deserialize_player(data: dict) -> Player:
        """Deserialize a Player from a dict."""
        player = Player(
            id=data.get('id', ''),
            prototype_id=data.get('prototype_id', 'player'),
            name=data.get('name', ''),
            position=tuple(data.get('position', [0, 0])),
            hp=data.get('hp', 50),
            max_hp=data.get('max_hp', 50),
            armor=data.get('armor', 0),
            sprite_char=data.get('sprite_char', '@'),
            sprite_color=tuple(data.get('sprite_color', [255, 255, 255])),
            speed=data.get('speed', 100),
            accuracy=data.get('accuracy', 0),
            strength=data.get('strength', 0),
            to_hit=data.get('to_hit', 0),
            vision_range=data.get('vision_range', 8),
            experience=data.get('experience', 0),
            player_level=data.get('player_level', 1),
            kills=data.get('kills', {}),
            damage_dealt=data.get('damage_dealt', 0),
            damage_taken=data.get('damage_taken', 0),
            turns_played=data.get('turns_played', 0),
            current_dungeon_level=data.get('current_dungeon_level', 1),
            deepest_level=data.get('deepest_level', 1),
        )
        # Restore inventory
        for item_data in data.get('inventory', []):
            player.inventory.append(SaveSystem.deserialize_item(item_data))
        # Restore equipment
        equipment_data = data.get('equipment', {})
        for slot, item_data in equipment_data.items():
            if item_data is not None:
                player.equipment[slot] = SaveSystem.deserialize_item(item_data)
            else:
                player.equipment[slot] = None
        return player

    @staticmethod
    def serialize_level(level) -> dict:
        """
        Serialize a Level to a dict.

        Stores cell types as compact grid and entity positions.
        """
        # Compact cell grid: list of lists of cell_type strings
        cell_grid = []
        explored_grid = []
        for x in range(level.width):
            col_cells = []
            col_explored = []
            for y in range(level.height):
                cell = level.cells[x][y]
                col_cells.append(cell.cell_type)
                col_explored.append(cell.explored)
            cell_grid.append(col_cells)
            explored_grid.append(col_explored)

        # Serialize beings (exclude player — serialized separately)
        beings = []
        for being in level.beings:
            if not isinstance(being, Player):
                being_data = SaveSystem.serialize_being(being)
                being_data['x'] = being.x
                being_data['y'] = being.y
                beings.append(being_data)

        # Serialize items on the ground
        items = []
        for item in level.items:
            item_data = SaveSystem.serialize_item(item)
            item_data['x'] = item.x if hasattr(item, 'x') else item.position[0]
            item_data['y'] = item.y if hasattr(item, 'y') else item.position[1]
            items.append(item_data)

        return {
            'width': level.width,
            'height': level.height,
            'dungeon_level': level.dungeon_level,
            'cell_grid': cell_grid,
            'explored_grid': explored_grid,
            'beings': beings,
            'items': items,
            'player_start': list(level.player_start) if level.player_start else None,
            'stairs_up_pos': list(level.stairs_up_pos) if level.stairs_up_pos else None,
            'stairs_down_pos': list(level.stairs_down_pos) if level.stairs_down_pos else None,
        }

    @staticmethod
    def deserialize_level(data: dict, registry=None) -> 'Level':
        """
        Deserialize a Level from a dict.

        Args:
            data: Level data dict
            registry: DataRegistry (unused but kept for API compatibility)

        Returns:
            Restored Level instance
        """
        from ..map.level import Level
        from ..map.cell import CellFactory

        width = data['width']
        height = data['height']
        dungeon_level = data['dungeon_level']

        level = Level(width, height, dungeon_level)

        # Restore cells from grid
        cell_grid = data['cell_grid']
        explored_grid = data.get('explored_grid', [])
        for x in range(width):
            for y in range(height):
                cell_type = cell_grid[x][y]
                level.cells[x][y] = CellFactory.create(cell_type)
                if explored_grid and x < len(explored_grid) and y < len(explored_grid[x]):
                    level.cells[x][y].explored = explored_grid[x][y]

        # Rebuild numpy arrays
        level.rebuild_arrays()

        # Restore special positions
        if data.get('player_start'):
            level.player_start = tuple(data['player_start'])
        if data.get('stairs_up_pos'):
            level.stairs_up_pos = tuple(data['stairs_up_pos'])
        if data.get('stairs_down_pos'):
            level.stairs_down_pos = tuple(data['stairs_down_pos'])

        # Restore beings
        for being_data in data.get('beings', []):
            being = SaveSystem.deserialize_being(being_data)
            bx = being_data.get('x', being.position[0])
            by = being_data.get('y', being.position[1])
            level.add_being(being, bx, by)

        # Restore ground items
        for item_data in data.get('items', []):
            item = SaveSystem.deserialize_item(item_data)
            ix = item_data.get('x', item.position[0])
            iy = item_data.get('y', item.position[1])
            level.add_item(item, ix, iy)

        return level

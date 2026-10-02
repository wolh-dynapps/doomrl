"""Player entity class."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Optional

from ..engine.constants import EquipSlot
from .being import Being

if TYPE_CHECKING:
    from .item import Item


@dataclass
class Player(Being):
    """
    Player character entity.

    Corresponds to TPlayer in dfplayer.pas.
    Adds equipment, progression, and statistics tracking.
    """

    # Progression
    experience: int = 0
    player_level: int = 1

    # Equipment slots
    equipment: dict[str, Item | None] = field(
        default_factory=lambda: {
            "weapon": None,
            "armor": None,
            "boots": None,
            "prepared1": None,
            "prepared2": None,
        }
    )

    # Statistics
    kills: dict[str, int] = field(default_factory=dict)
    damage_dealt: int = 0
    damage_taken: int = 0
    turns_played: int = 0

    # Dungeon progress
    current_dungeon_level: int = 1
    deepest_level: int = 1

    def __post_init__(self):
        """Initialize player-specific defaults."""
        super().__post_init__() if hasattr(super(), "__post_init__") else None
        # Player always uses manual control (no AI)
        self.ai_type = "player"

    def equip(self, item: Item, slot: EquipSlot) -> Optional[Item]:
        """
        Equip item to slot.

        Args:
            item: Item to equip
            slot: Equipment slot

        Returns:
            Previously equipped item (if any)
        """
        slot_name = self._slot_to_name(slot)
        old_item = self.equipment.get(slot_name)
        self.equipment[slot_name] = item
        return old_item

    def unequip(self, slot: EquipSlot) -> Optional[Item]:
        """
        Remove item from slot.

        Args:
            slot: Equipment slot to clear

        Returns:
            Unequipped item (if any)
        """
        slot_name = self._slot_to_name(slot)
        item = self.equipment.get(slot_name)
        self.equipment[slot_name] = None
        return item

    def get_equipped_weapon(self) -> Optional[Item]:
        """Get currently equipped weapon."""
        return self.equipment.get("weapon")

    def get_equipped_armor(self) -> Item | None:
        """Get currently equipped armor."""
        return self.equipment.get("armor")

    def gain_xp(self, amount: int) -> bool:
        """
        Gain experience points.

        Args:
            amount: XP to add

        Returns:
            True if leveled up
        """
        self.experience += amount
        required = self.xp_for_next_level()
        if self.experience >= required:
            self.player_level += 1
            return True
        return False

    def xp_for_next_level(self) -> int:
        """
        Calculate XP required for next level.

        Returns:
            XP threshold for next level
        """
        # Simple formula: level^2 * 100
        return (self.player_level**2) * 100

    def record_kill(self, being: Being) -> None:
        """
        Record kill statistics.

        Args:
            being: Being that was killed
        """
        proto_id = being.prototype_id
        self.kills[proto_id] = self.kills.get(proto_id, 0) + 1

    def action(self) -> None:
        """
        Player action - waits for input.

        Overrides Being.action() to indicate player control.
        Actual input handling done by game loop.
        """
        pass

    @staticmethod
    def _slot_to_name(slot: EquipSlot) -> str:
        """Convert EquipSlot enum to slot name."""
        slot_map = {
            EquipSlot.WEAPON: "weapon",
            EquipSlot.ARMOR: "armor",
            EquipSlot.BOOTS: "boots",
            EquipSlot.PREPARED1: "prepared1",
            EquipSlot.PREPARED2: "prepared2",
        }
        return slot_map.get(slot, "weapon")

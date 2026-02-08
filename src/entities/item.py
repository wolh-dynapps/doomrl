"""Item entity class and dice roll utility."""

import re
import random
from dataclasses import dataclass, field
from typing import Dict, Optional, Tuple, TYPE_CHECKING

from .thing import Thing
from ..engine.constants import ItemType, DamageType

if TYPE_CHECKING:
    from ..data.models import ItemData


@dataclass
class DiceRoll:
    """
    Dice notation parser and roller.

    Handles formats like "2d6", "3d4+5", "1d10-2"
    """
    num_dice: int
    num_sides: int
    bonus: int = 0

    @classmethod
    def parse(cls, notation: str) -> 'DiceRoll':
        """
        Parse dice notation string.

        Args:
            notation: Dice notation like "2d6", "3d4+5", "1d10-2"

        Returns:
            DiceRoll instance

        Raises:
            ValueError: If notation is invalid
        """
        if not notation or not isinstance(notation, str):
            raise ValueError(f"Invalid dice notation: {notation}")

        # Pattern: NdM, NdM+B, NdM-B
        pattern = r'^(\d+)d(\d+)([+-]\d+)?$'
        match = re.match(pattern, notation.strip().lower())

        if not match:
            raise ValueError(f"Invalid dice notation: {notation}")

        num_dice = int(match.group(1))
        num_sides = int(match.group(2))
        bonus = int(match.group(3)) if match.group(3) else 0

        return cls(num_dice=num_dice, num_sides=num_sides, bonus=bonus)

    def roll(self) -> int:
        """
        Roll the dice.

        Returns:
            Random result within min/max range
        """
        total = sum(random.randint(1, self.num_sides) for _ in range(self.num_dice))
        return total + self.bonus

    def min(self) -> int:
        """Minimum possible roll."""
        return self.num_dice + self.bonus

    def max(self) -> int:
        """Maximum possible roll."""
        return (self.num_dice * self.num_sides) + self.bonus

    def average(self) -> float:
        """Average roll value."""
        avg_per_die = (1 + self.num_sides) / 2.0
        return (self.num_dice * avg_per_die) + self.bonus

    def __str__(self) -> str:
        """String representation."""
        base = f"{self.num_dice}d{self.num_sides}"
        if self.bonus > 0:
            return f"{base}+{self.bonus}"
        elif self.bonus < 0:
            return f"{base}{self.bonus}"
        return base


@dataclass
class Item(Thing):
    """
    Item entity - weapons, armor, consumables.

    Corresponds to TItem in dfitem.pas.
    """
    # Item classification
    item_type: ItemType = ItemType.RANGED

    # Weapon properties
    damage_dice: Optional[str] = None
    damage_type: DamageType = DamageType.BULLET
    ammo_type: Optional[str] = None
    ammo_current: int = 0
    ammo_max: int = 0
    accuracy_bonus: int = 0
    fire_time: int = 100  # Action cost to fire
    reload_time: int = 100  # Action cost to reload
    range: int = 0  # Max range (0 = unlimited)
    radius: int = 0  # Explosion radius

    # Armor properties
    armor_value: int = 0  # Base armor value
    armor_durability: int = 0  # Current durability
    armor_max_durability: int = 0  # Max durability
    protection: Dict[str, int] = field(default_factory=dict)  # Damage type -> resistance

    # Missile appearance
    missile_char: str = '-'
    missile_color: Tuple[int, int, int] = (255, 255, 255)

    # Stacking
    stackable: bool = False
    stack_count: int = 1

    # Cached dice roller
    _dice: Optional[DiceRoll] = field(default=None, init=False, repr=False)

    def is_weapon(self) -> bool:
        """Check if item is a weapon."""
        return self.item_type in (ItemType.RANGED, ItemType.MELEE)

    def is_armor(self) -> bool:
        """Check if item is armor."""
        return self.item_type == ItemType.ARMOR

    def is_ammo(self) -> bool:
        """Check if item is ammunition."""
        return self.item_type == ItemType.AMMO

    def is_consumable(self) -> bool:
        """Check if item is consumable."""
        return self.item_type == ItemType.CONSUMABLE

    def can_fire(self) -> bool:
        """Check if weapon can fire (has ammo or doesn't need it)."""
        if not self.is_weapon():
            return False
        if self.ammo_type is None:
            return True  # Melee or doesn't use ammo
        return self.ammo_current > 0

    def reload(self, ammo_item: 'Item') -> int:
        """
        Reload weapon with ammo.

        Args:
            ammo_item: Ammo item to load from

        Returns:
            Amount of ammo loaded
        """
        if not self.ammo_type or ammo_item.prototype_id != self.ammo_type:
            return 0

        space_available = self.ammo_max - self.ammo_current
        ammo_to_load = min(space_available, ammo_item.stack_count)

        self.ammo_current += ammo_to_load
        ammo_item.stack_count -= ammo_to_load

        return ammo_to_load

    def roll_damage(self) -> int:
        """
        Roll weapon damage.

        Returns:
            Random damage value
        """
        if not self.damage_dice:
            return 0

        if self._dice is None:
            self._dice = DiceRoll.parse(self.damage_dice)

        return self._dice.roll()

    @classmethod
    def from_data(cls, data: 'ItemData') -> 'Item':
        """
        Factory method: create Item from ItemData.

        Args:
            data: Validated ItemData from YAML

        Returns:
            New Item instance with properties from data
        """
        from ..engine.constants import COLOR_MAP

        # Parse colors
        color = COLOR_MAP.get(data.color.lower(), (255, 255, 255))
        missile_color = COLOR_MAP.get(data.missile_color.lower(), (255, 255, 255))

        # Parse item type
        item_type_map = {
            'ranged': ItemType.RANGED,
            'melee': ItemType.MELEE,
            'armor': ItemType.ARMOR,
            'ammo': ItemType.AMMO,
            'consumable': ItemType.CONSUMABLE,
            'boots': ItemType.BOOTS,
        }
        item_type = item_type_map.get(data.type.lower(), ItemType.RANGED)

        # Parse damage type
        damage_type_map = {
            'bullet': DamageType.BULLET,
            'shrapnel': DamageType.SHRAPNEL,
            'melee': DamageType.MELEE,
            'fire': DamageType.FIRE,
            'acid': DamageType.ACID,
            'plasma': DamageType.PLASMA,
        }
        damage_type = damage_type_map.get(data.damage_type.lower(), DamageType.BULLET)

        # Create item
        item = cls(
            prototype_id=data.id,
            name=data.name,
            sprite_char=data.ascii,
            sprite_color=color,
            item_type=item_type,
            damage_dice=data.damage,
            damage_type=damage_type,
            ammo_type=data.ammo_type,
            ammo_max=data.ammo_max,
            ammo_current=data.ammo_max,  # Start fully loaded
            accuracy_bonus=data.accuracy,
            fire_time=data.fire_time,
            reload_time=data.reload_time,
            range=data.range,
            radius=data.radius,
            armor_value=data.armor_value,
            armor_durability=data.armor_durability,
            armor_max_durability=data.armor_durability,
            protection=data.protection if data.protection else {},
            missile_char=data.missile_char,
            missile_color=missile_color,
            stackable=(item_type == ItemType.AMMO),
            blocks_movement=False,  # Items don't block movement
        )

        return item

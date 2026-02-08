"""Being entity class - creatures and monsters."""

from dataclasses import dataclass, field
from typing import Tuple, Dict, Optional, TYPE_CHECKING
from weakref import ref

from .thing import Thing

if TYPE_CHECKING:
    from .item import Item
    from ..data.models import BeingData


@dataclass
class Being(Thing):
    """
    Creature entity - monsters and NPCs.

    Corresponds to TBeing in dfbeing.pas.
    Adds AI, combat stats, inventory, and actions.
    """
    # Combat stats
    speed: int = 100  # Action speed (100 = normal, higher = faster)
    accuracy: int = 0  # Base accuracy bonus
    strength: int = 0  # Damage bonus
    to_hit: int = 0  # Additional to-hit modifier
    vision_range: int = 8  # Sight range in tiles

    # Inventory
    inventory: list['Item'] = field(default_factory=list)

    # Natural weapon (for creatures without equipment)
    natural_weapon: Optional[str] = None  # Damage dice like "1d6"

    # AI
    ai_type: str = "none"  # AI behavior type (simple, demon, etc.)

    # Progression
    xp_value: int = 0  # XP awarded when killed
    min_level: int = 0  # Minimum dungeon level for spawning
    max_level: int = 25  # Maximum dungeon level for spawning

    # Resistances (damage type -> resistance percentage)
    resistances: Dict[str, int] = field(default_factory=dict)

    # State
    dead: bool = False

    def action(self) -> None:
        """
        Execute one action (AI decision or player input).

        Overridden by subclasses (Player for input, monsters for AI).
        """
        pass

    def can_see(self, target_pos: Tuple[int, int]) -> bool:
        """
        Check if being can see target position.

        Args:
            target_pos: (x, y) coordinates to check

        Returns:
            True if target is visible (within vision range and line of sight)
        """
        # Simplified - full LOS implemented in later plans
        dx = abs(target_pos[0] - self.position[0])
        dy = abs(target_pos[1] - self.position[1])
        distance = max(dx, dy)  # Chebyshev distance
        return distance <= self.vision_range

    def move_to(self, x: int, y: int) -> None:
        """
        Update being's position.

        Args:
            x: New x coordinate
            y: New y coordinate
        """
        self.position = (x, y)

    def add_to_inventory(self, item: 'Item') -> bool:
        """
        Add item to inventory.

        Args:
            item: Item to add

        Returns:
            True if successful
        """
        self.inventory.append(item)
        return True

    def remove_from_inventory(self, item: 'Item') -> bool:
        """
        Remove item from inventory.

        Args:
            item: Item to remove

        Returns:
            True if item was found and removed
        """
        if item in self.inventory:
            self.inventory.remove(item)
            return True
        return False

    def die(self) -> None:
        """Mark being as dead."""
        self.dead = True
        self.hp = 0

    @classmethod
    def from_data(cls, data: 'BeingData') -> 'Being':
        """
        Factory method: create Being from BeingData.

        Args:
            data: Validated BeingData from YAML

        Returns:
            New Being instance with properties from data
        """
        from ..engine.constants import COLOR_MAP

        # Parse color string to RGB tuple
        color = COLOR_MAP.get(data.color.lower(), (255, 255, 255))

        # Parse resistances
        resistances = data.resist if data.resist else {}

        being = cls(
            prototype_id=data.id,
            name=data.name,
            sprite_char=data.ascii,
            sprite_color=color,
            hp=data.hp,
            max_hp=data.hp,
            armor=data.armor,
            speed=data.speed,
            accuracy=data.accuracy,
            strength=data.strength,
            to_hit=data.to_hit,
            vision_range=data.vision_range,
            min_level=data.min_level,
            max_level=data.max_level,
            xp_value=data.xp_value,
            ai_type=data.ai_type,
            resistances=resistances,
        )

        # Handle natural weapon
        if isinstance(data.weapon, str):
            being.natural_weapon = data.weapon
        elif data.weapon is not None:
            # NaturalWeaponData - extract damage dice
            being.natural_weapon = getattr(data.weapon, 'damage', '1d3')

        return being

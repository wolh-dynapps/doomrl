"""Base Thing entity class - root of entity hierarchy."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING
from uuid import uuid4

if TYPE_CHECKING:
    from ..engine.constants import DamageType


@dataclass
class Thing:
    """
    Base entity class representing any game object.

    Corresponds to TThing in dfthing.pas.
    All entities (beings, items) inherit from this.
    """

    # Identity
    id: str = field(default_factory=lambda: str(uuid4()))
    prototype_id: str = ""
    name: str = ""

    # Position
    position: tuple[int, int] = (0, 0)

    # Combat stats
    hp: int = 0
    max_hp: int = 0
    armor: int = 0

    # Rendering
    sprite_char: str = "?"
    sprite_color: tuple[int, int, int] = (255, 255, 255)

    # Physics
    blocks_movement: bool = True

    # Hook system (simplified for now - full implementation in later plans)
    active_hooks: set[int] = field(default_factory=set)

    def is_alive(self) -> bool:
        """Check if entity has positive HP."""
        return self.hp > 0

    def take_damage(self, amount: int, damage_type: DamageType) -> int:
        """
        Apply damage to entity, respecting armor.

        Args:
            amount: Raw damage amount
            damage_type: Type of damage (for resistances in subclasses)

        Returns:
            Actual damage dealt after armor reduction
        """
        # Simple armor reduction (1 armor = 1 damage reduction)
        reduced_damage = max(0, amount - self.armor)
        self.hp = max(0, self.hp - reduced_damage)
        return reduced_damage

    def destroy(self) -> None:
        """Cleanup method called when entity is destroyed."""
        pass

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self.id[:8]}, proto={self.prototype_id}, name={self.name})"

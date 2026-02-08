"""Game systems module."""

from .combat import CombatSystem
from .damage import calculate_damage, apply_damage, handle_death

__all__ = [
    'CombatSystem',
    'calculate_damage',
    'apply_damage',
    'handle_death',
]

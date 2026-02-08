"""Turn scheduler for round-robin turn processing with speed modifiers."""

from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from ..entities.being import Being
    from ..entities.player import Player
    from ..map.level import Level


class TurnScheduler:
    """
    Simple round-robin turn scheduler with speed-based action frequency.

    Matches original DoomRL: simple list iteration, not complex energy system.
    Speed modifies action frequency:
    - speed >= 100: acts every turn
    - speed >= 130: gets extra actions (energy accumulator)
    - speed < 100: acts less frequently
    """

    def __init__(self):
        """Initialize the turn scheduler."""
        self.beings: list['Being'] = []
        self.current_index: int = 0
        # Energy accumulator per being (for speed)
        self.energy: dict[str, int] = {}

    def reset(self, level: 'Level', player: 'Player') -> None:
        """
        Reset scheduler with current level beings.

        Args:
            level: Current level
            player: Player character (always first)
        """
        # Player first, then all non-dead, non-player beings
        self.beings = [player]
        for being in level.beings:
            if not being.dead and being.ai_type != "player":
                self.beings.append(being)

        self.current_index = 0
        # Initialize energy for all beings
        self.energy = {being.id: 0 for being in self.beings}

    def next_actor(self) -> Optional['Being']:
        """
        Get next being that should act.

        Uses energy accumulator: each turn, add being's speed.
        If energy >= 100, being acts and energy -= 100.

        Returns:
            Next being to act, or None if list empty
        """
        if not self.beings:
            return None

        # Try each being in round-robin order
        attempts = 0
        max_attempts = len(self.beings) * 2  # Prevent infinite loop

        while attempts < max_attempts:
            being = self.beings[self.current_index]

            # Skip dead beings
            if being.dead:
                self.current_index = (self.current_index + 1) % len(self.beings)
                attempts += 1
                continue

            # Add energy based on speed
            self.energy[being.id] = self.energy.get(being.id, 0) + being.speed

            # If energy >= 100, being acts
            if self.energy[being.id] >= 100:
                self.energy[being.id] -= 100
                # Advance to next being for next call
                self.current_index = (self.current_index + 1) % len(self.beings)
                return being

            # Not enough energy, try next being
            self.current_index = (self.current_index + 1) % len(self.beings)
            attempts += 1

        # All beings exhausted energy, return None
        return None

    def remove_being(self, being: 'Being') -> None:
        """
        Remove being from scheduler (when killed).

        Args:
            being: Being to remove
        """
        if being in self.beings:
            # If we're past this being, no index adjustment needed
            # If we're at or before this being, adjust index
            being_index = self.beings.index(being)
            if being_index <= self.current_index and self.current_index > 0:
                self.current_index -= 1

            self.beings.remove(being)
            if being.id in self.energy:
                del self.energy[being.id]

    def add_being(self, being: 'Being') -> None:
        """
        Add being to scheduler (when spawned).

        Args:
            being: Being to add
        """
        self.beings.append(being)
        self.energy[being.id] = 0

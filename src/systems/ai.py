"""Monster AI system with pathfinding and combat decisions."""

from __future__ import annotations
import random
from typing import TYPE_CHECKING, Optional, Tuple

if TYPE_CHECKING:
    from ..entities.being import Being
    from ..entities.player import Player
    from ..map.level import Level


class MonsterAI:
    """
    Monster AI system implementing behavior patterns from original DoomRL.

    AI types:
    - ranged_evasive: Former Human / Sergeant (fire and move to cover)
    - melee_charge: Demon / Lost Soul (charge player, melee attack)
    - melee_ranged: Imp (melee when close, ranged otherwise)
    - ranged: Cacodemon (stay at range, fire)
    - simple: Fallback (move toward, attack adjacent)
    """

    def __init__(self, level: 'Level', combat_system=None):
        """
        Initialize AI system.

        Args:
            level: Current level
            combat_system: Combat system reference (optional, may be from parallel plan)
        """
        self.level = level
        self.combat = combat_system

    def take_turn(self, being: 'Being', player: 'Player') -> None:
        """
        Execute one AI turn for a being.

        Args:
            being: Monster to act
            player: Player to target
        """
        if being.dead or being.ai_type == "player":
            return

        # Dispatch to appropriate AI method
        ai_method = {
            "ranged_evasive": self.ai_ranged_evasive,
            "melee_charge": self.ai_melee_charge,
            "melee_ranged": self.ai_melee_ranged,
            "ranged": self.ai_ranged,
            "simple": self.ai_simple,
        }.get(being.ai_type, self.ai_simple)

        ai_method(being, player)

    def ai_ranged_evasive(self, being: 'Being', player: 'Player') -> None:
        """
        Former Human / Sergeant AI: fire at player, then move to cover.

        1. If can see player and in range: fire
        2. After firing, 30% chance to move to cover
        3. If out of range: move toward player
        4. If can't see player: wander
        """
        if not self.can_see_player(being, player):
            self.wander(being)
            return

        # Check if in weapon range
        distance = self.distance_to(being.position, player.position)

        # Try to fire if in range
        if distance <= 8 and self.try_fire(being, player):
            # After firing, sometimes move to cover
            if random.random() < 0.3:
                self.move_away(being, player.position)
            return

        # Move toward player
        self.move_toward(being, player.position)

    def ai_melee_charge(self, being: 'Being', player: 'Player') -> None:
        """
        Demon / Lost Soul AI: charge player, melee attack when adjacent.

        1. If adjacent to player: melee attack
        2. If can see player: move toward player
        3. If can't see player: wander or stay
        """
        if not self.can_see_player(being, player):
            # Wander 50% of the time, otherwise stay
            if random.random() < 0.5:
                self.wander(being)
            return

        # Check if adjacent
        distance = self.distance_to(being.position, player.position)
        if distance <= 1:
            # Melee attack
            self.try_melee(being, player)
            return

        # Move toward player
        self.move_toward(being, player.position)

    def ai_melee_ranged(self, being: 'Being', player: 'Player') -> None:
        """
        Imp AI: melee when close, ranged otherwise.

        1. If adjacent to player: melee attack (prefer melee)
        2. If can see player and in range: fire ranged
        3. If can see player but out of range: move toward
        4. If can't see player: wander
        """
        if not self.can_see_player(being, player):
            self.wander(being)
            return

        distance = self.distance_to(being.position, player.position)

        # Prefer melee when adjacent
        if distance <= 1:
            self.try_melee(being, player)
            return

        # Try ranged attack
        if distance <= 6 and self.try_fire(being, player):
            return

        # Move toward player
        self.move_toward(being, player.position)

    def ai_ranged(self, being: 'Being', player: 'Player') -> None:
        """
        Cacodemon AI: stay at range, fire.

        1. If can see player and in range: fire
        2. If too close (adjacent): move away
        3. If out of range: move toward
        4. If can't see player: wander
        """
        if not self.can_see_player(being, player):
            self.wander(being)
            return

        distance = self.distance_to(being.position, player.position)

        # Too close, back away
        if distance <= 2:
            self.move_away(being, player.position)
            return

        # Fire if in range
        if distance <= 8 and self.try_fire(being, player):
            return

        # Move toward player
        self.move_toward(being, player.position)

    def ai_simple(self, being: 'Being', player: 'Player') -> None:
        """
        Simple fallback AI: move toward player, attack when adjacent.
        """
        if not self.can_see_player(being, player):
            self.wander(being)
            return

        distance = self.distance_to(being.position, player.position)
        if distance <= 1:
            self.try_melee(being, player)
            return

        self.move_toward(being, player.position)

    # Helper methods

    def can_see_player(self, being: 'Being', player: 'Player') -> bool:
        """
        Check if monster can see player.

        Uses simple LOS check (Bresenham line).
        Monsters don't need full FOV - just LOS to player.

        Args:
            being: Monster
            player: Player

        Returns:
            True if player is visible
        """
        # Check distance first
        distance = self.distance_to(being.position, player.position)
        if distance > being.vision_range:
            return False

        # Simple LOS: check if player is in level's visible array
        # (assumes player FOV was computed)
        px, py = player.position
        if 0 <= px < self.level.width and 0 <= py < self.level.height:
            # For now, simple check: if within range, can see
            # TODO: Implement proper Bresenham LOS in future
            return True

        return False

    def distance_to(self, a: Tuple[int, int], b: Tuple[int, int]) -> float:
        """
        Chebyshev distance (max of dx, dy) - used for range checks.

        Args:
            a: Position A
            b: Position B

        Returns:
            Distance (integer for Chebyshev)
        """
        dx = abs(b[0] - a[0])
        dy = abs(b[1] - a[1])
        return max(dx, dy)

    def move_toward(self, being: 'Being', target_pos: Tuple[int, int]) -> bool:
        """
        Move being toward target using pathfinding.

        Args:
            being: Being to move
            target_pos: Target position

        Returns:
            True if moved successfully
        """
        from ..map.pathfinding import find_path

        # Find path
        path = find_path(self.level.walkable, being.position, target_pos)

        if not path or len(path) < 2:
            return False

        # Move to next step (path[0] is current position, path[1] is next step)
        next_pos = path[1]
        nx, ny = next_pos

        # Check if walkable (another being might have moved there)
        if not self.level.is_walkable(nx, ny):
            return False

        # Move
        being.move_to(nx, ny)
        return True

    def move_away(self, being: 'Being', target_pos: Tuple[int, int]) -> bool:
        """
        Move being away from target position.

        Args:
            being: Being to move
            target_pos: Position to avoid

        Returns:
            True if moved successfully
        """
        bx, by = being.position
        tx, ty = target_pos

        # Calculate opposite direction
        dx = bx - tx
        dy = by - ty

        # Normalize to unit direction
        if abs(dx) > 0:
            dx = dx // abs(dx)
        if abs(dy) > 0:
            dy = dy // abs(dy)

        # Try to move in opposite direction
        nx = bx + dx
        ny = by + dy

        if self.level.is_walkable(nx, ny):
            being.move_to(nx, ny)
            return True

        return False

    def wander(self, being: 'Being') -> None:
        """
        Move to random adjacent walkable cell.

        Args:
            being: Being to move
        """
        bx, by = being.position

        # All 8 directions
        directions = [
            (-1, -1), (0, -1), (1, -1),
            (-1, 0),           (1, 0),
            (-1, 1),  (0, 1),  (1, 1),
        ]

        # Shuffle and try each
        random.shuffle(directions)
        for dx, dy in directions:
            nx = bx + dx
            ny = by + dy
            if self.level.is_walkable(nx, ny):
                being.move_to(nx, ny)
                return

    def try_fire(self, being: 'Being', player: 'Player') -> bool:
        """
        Try to fire weapon at player.

        Args:
            being: Being firing
            player: Target

        Returns:
            True if fired successfully
        """
        # If combat system not available yet (parallel plan), just return False
        if self.combat is None:
            return False

        # Check if being has natural weapon
        if being.natural_weapon:
            # Natural weapons always work
            # Call combat system to handle attack
            try:
                self.combat.ranged_attack(being, player, self.level)
                return True
            except AttributeError:
                # Combat system not fully implemented yet
                return False

        return False

    def try_melee(self, being: 'Being', player: 'Player') -> bool:
        """
        Try to melee attack player.

        Args:
            being: Being attacking
            player: Target

        Returns:
            True if attacked successfully
        """
        # If combat system not available yet (parallel plan), just return False
        if self.combat is None:
            return False

        # Call combat system to handle attack
        try:
            self.combat.melee_attack(being, player, self.level)
            return True
        except AttributeError:
            # Combat system not fully implemented yet
            return False

"""Tab-targeting system for ranged combat.

Faithful port of original DoomRL targeting: tab cycles visible enemies,
displays targeting line, fire confirms attack on selected target.
"""

from typing import List, Tuple, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from ..entities.being import Being
    from ..entities.player import Player
    from ..map.level import Level
    from ..systems.combat import CombatSystem

import tcod.console

from ..engine.constants import ItemType, YELLOW, WHITE, LIGHTRED, LIGHTGRAY


class TargetingSystem:
    """
    Tab-targeting system for ranged combat.

    Cycles through visible enemies sorted by distance, displays a
    Bresenham targeting line from player to current target, and fires
    the equipped ranged weapon on confirmation.
    """

    def __init__(self):
        """Initialize targeting system."""
        self.visible_targets: List['Being'] = []
        self.current_target_index: int = 0
        self.targeting_line: List[Tuple[int, int]] = []
        self.active: bool = False

    def start_targeting(self, player: 'Player', level: 'Level') -> None:
        """
        Begin targeting mode.

        Finds all visible enemies, sorts by distance (closest first).
        If no targets are visible, sets active = False.

        Args:
            player: Player character
            level: Current level for FOV checks
        """
        self.visible_targets = []
        self.current_target_index = 0
        self.targeting_line = []

        px, py = player.position

        # Find visible enemies
        for being in level.beings:
            if being is player or being.dead:
                continue
            bx, by = being.x, being.y
            # Check if in FOV
            if 0 <= bx < level.width and 0 <= by < level.height:
                if level.visible[bx, by]:
                    self.visible_targets.append(being)

        if not self.visible_targets:
            self.active = False
            return

        # Sort by Chebyshev distance (closest first)
        self.visible_targets.sort(
            key=lambda b: max(abs(b.x - px), abs(b.y - py))
        )

        # Calculate line to first target
        self._update_targeting_line(player)
        self.active = True

    def cycle_target(self, forward: bool = True) -> None:
        """
        Cycle to next (or previous) target.

        Wraps around the target list.

        Args:
            forward: If True, advance to next target; if False, go back
        """
        if not self.visible_targets:
            return

        if forward:
            self.current_target_index = (self.current_target_index + 1) % len(self.visible_targets)
        else:
            self.current_target_index = (self.current_target_index - 1) % len(self.visible_targets)

    def update_line(self, player: 'Player') -> None:
        """
        Recalculate targeting line after cycling.

        Args:
            player: Player character (for start position)
        """
        self._update_targeting_line(player)

    def get_current_target(self) -> Optional['Being']:
        """
        Get the currently selected target.

        Returns:
            Current target Being, or None if no targets
        """
        if not self.visible_targets:
            return None
        if 0 <= self.current_target_index < len(self.visible_targets):
            return self.visible_targets[self.current_target_index]
        return None

    def fire(self, player: 'Player', combat: 'CombatSystem') -> bool:
        """
        Fire at the current target using equipped ranged weapon.

        Args:
            player: Player character
            combat: Combat system reference

        Returns:
            True if weapon was fired, False if couldn't fire
        """
        target = self.get_current_target()
        if target is None:
            self.active = False
            return False

        weapon = player.get_equipped_weapon()
        if weapon is None:
            self.active = False
            return False

        # Check weapon is ranged
        if weapon.item_type != ItemType.RANGED:
            self.active = False
            return False

        # Fire
        hit = combat.ranged_attack(player, target, weapon)
        self.active = False
        return True  # Fired regardless of hit/miss

    def cancel(self) -> None:
        """Cancel targeting mode."""
        self.active = False
        self.visible_targets = []
        self.targeting_line = []
        self.current_target_index = 0

    def render(self, console: tcod.console.Console, map_y_offset: int = 1) -> None:
        """
        Render targeting overlay on the console.

        Draws:
        - Targeting line in yellow '*' characters
        - Target highlighted at endpoint
        - Target info bar at bottom

        Args:
            console: tcod console to draw on
            map_y_offset: Y offset for map rendering (default 1 for message row)
        """
        if not self.active:
            return

        target = self.get_current_target()
        if target is None:
            return

        # Draw targeting line (skip first cell = player, skip last = target)
        for x, y in self.targeting_line[1:-1]:
            console.print(x, y + map_y_offset, '*', fg=YELLOW)

        # Highlight target
        tx, ty = target.x, target.y
        char = getattr(target, 'sprite_char', '?')
        console.print(tx, ty + map_y_offset, char, fg=LIGHTRED)

        # Target info bar
        info = f"Target: {target.name}  HP:{target.hp}/{target.max_hp}"
        console.print(0, console.height - 3, info, fg=YELLOW)

        # Target index indicator
        idx_info = f"[{self.current_target_index + 1}/{len(self.visible_targets)}]"
        console.print(len(info) + 2, console.height - 3, idx_info, fg=LIGHTGRAY)

    def _update_targeting_line(self, player: 'Player') -> None:
        """Calculate Bresenham line from player to current target."""
        target = self.get_current_target()
        if target is None:
            self.targeting_line = []
            return

        px, py = player.position
        tx, ty = target.x, target.y
        self.targeting_line = self._bresenham_line(px, py, tx, ty)

    @staticmethod
    def _bresenham_line(x0: int, y0: int, x1: int, y1: int) -> List[Tuple[int, int]]:
        """
        Bresenham line algorithm.

        Args:
            x0, y0: Start position
            x1, y1: End position

        Returns:
            List of (x, y) cells along the line
        """
        cells = []
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy

        x, y = x0, y0
        while True:
            cells.append((x, y))
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

        return cells

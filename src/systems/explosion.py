"""Explosion and AOE damage system."""

import math
from typing import TYPE_CHECKING, Optional, List, Tuple

if TYPE_CHECKING:
    from ..entities.being import Being
    from ..engine.hooks import HookSystem
    from ..map.level import Level

from ..engine.constants import DamageType
from ..entities.item import DiceRoll
from .damage import apply_damage


def create_explosion(
    center: Tuple[int, int],
    radius: int,
    damage_dice: str,
    damage_type: DamageType,
    source: Optional['Being'],
    level: 'Level',
    hooks: 'HookSystem'
) -> List['Being']:
    """
    Create explosion with AOE damage and knockback.

    DoomRL explosion mechanics:
    1. Get all cells within radius (circular distance)
    2. Check LOS from center (explosions don't go through walls)
    3. Calculate distance-based falloff
    4. Damage all beings in radius (including source if close!)
    5. Apply knockback away from center
    6. Destroy items at center

    Args:
        center: Explosion center (x, y)
        radius: Explosion radius in cells
        damage_dice: Base damage dice (e.g., "6d6")
        damage_type: Type of damage
        source: Being that caused explosion (can be None)
        level: Level to affect
        hooks: Hook system for damage dispatch

    Returns:
        List of beings that were hit
    """
    # Get all cells in radius
    cells = get_cells_in_radius(center, radius)

    # Roll base damage once
    dice = DiceRoll.parse(damage_dice)
    base_damage = dice.roll()

    hit_beings = []

    # Process each cell
    for cell_x, cell_y in cells:
        # Check bounds
        if not (0 <= cell_x < level.width and 0 <= cell_y < level.height):
            continue

        # Check LOS from center (explosions blocked by walls)
        if not has_explosion_los(center, (cell_x, cell_y), level):
            continue

        # Calculate distance for falloff
        distance = calculate_distance(center, (cell_x, cell_y))

        # Damage falloff: full at center, reduced by distance
        # Formula: base_damage * max(0, (radius + 1 - distance)) / (radius + 1)
        if distance > radius:
            continue

        falloff_factor = max(0, (radius + 1 - distance)) / (radius + 1)
        cell_damage = int(base_damage * falloff_factor)

        # Damage beings at this cell
        being = level.get_being_at(cell_x, cell_y)
        if being and not being.dead:
            apply_damage(being, cell_damage, damage_type, source, hooks)
            hit_beings.append(being)

            # Apply knockback
            if distance < radius:  # Only knockback if not at edge
                apply_knockback(being, center, 1, level)

    # Destroy items at center cell
    center_x, center_y = center
    if 0 <= center_x < level.width and 0 <= center_y < level.height:
        cell = level.cells[center_x][center_y]
        # Remove all items from center
        for item in cell.items[:]:  # Copy list to avoid modification during iteration
            level.remove_item(item)

    return hit_beings


def apply_knockback(
    being: 'Being',
    explosion_center: Tuple[int, int],
    distance: int,
    level: 'Level'
) -> None:
    """
    Push being away from explosion center.

    Args:
        being: Being to push
        explosion_center: Center of explosion
        distance: Max cells to push
        level: Level for walkability checks
    """
    # Calculate direction vector from center to being
    dx = being.position[0] - explosion_center[0]
    dy = being.position[1] - explosion_center[1]

    # Normalize direction (approximate - use sign)
    if dx != 0:
        dx = 1 if dx > 0 else -1
    if dy != 0:
        dy = 1 if dy > 0 else -1

    # Special case: being at exact center, choose random direction
    if dx == 0 and dy == 0:
        import random
        dx = random.choice([-1, 0, 1])
        dy = random.choice([-1, 0, 1])

    # Try to push being in that direction
    for _ in range(distance):
        new_x = being.position[0] + dx
        new_y = being.position[1] + dy

        # Check if target cell is walkable
        if level.is_walkable(new_x, new_y):
            being.position = (new_x, new_y)
        else:
            break  # Hit wall or another being, stop


def get_cells_in_radius(
    center: Tuple[int, int],
    radius: int
) -> List[Tuple[int, int]]:
    """
    Get all cells within radius of center (circular).

    Uses Euclidean distance for circular AOE.

    Args:
        center: Center position (x, y)
        radius: Radius in cells

    Returns:
        List of (x, y) positions within radius
    """
    cells = []
    cx, cy = center

    # Scan square bounding box
    for x in range(cx - radius, cx + radius + 1):
        for y in range(cy - radius, cy + radius + 1):
            # Check if within circular radius
            distance = calculate_distance(center, (x, y))
            if distance <= radius:
                cells.append((x, y))

    return cells


def calculate_distance(pos1: Tuple[int, int], pos2: Tuple[int, int]) -> float:
    """
    Calculate Euclidean distance between two positions.

    Args:
        pos1: First position (x, y)
        pos2: Second position (x, y)

    Returns:
        Euclidean distance
    """
    dx = pos2[0] - pos1[0]
    dy = pos2[1] - pos1[1]
    return math.sqrt(dx * dx + dy * dy)


def has_explosion_los(
    center: Tuple[int, int],
    target: Tuple[int, int],
    level: 'Level'
) -> bool:
    """
    Check if explosion can reach target from center.

    Explosions are blocked by opaque cells (walls).

    Args:
        center: Explosion center
        target: Target position
        level: Level to check

    Returns:
        True if LOS is clear, False if blocked
    """
    # Simple Bresenham line check
    x0, y0 = center
    x1, y1 = target

    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy

    x, y = x0, y0

    while True:
        # Check if current cell blocks
        if 0 <= x < level.width and 0 <= y < level.height:
            if not level.transparent[x, y]:
                # Check if we've reached target (target cell itself doesn't block)
                if x == x1 and y == y1:
                    return True
                return False  # Blocked by wall
        else:
            return False  # Out of bounds

        if x == x1 and y == y1:
            return True

        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x += sx
        if e2 < dx:
            err += dx
            y += sy

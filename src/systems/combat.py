"""Combat system - ranged, melee, and reload mechanics."""

import random
from typing import Optional, TYPE_CHECKING, Tuple, List

if TYPE_CHECKING:
    from ..entities.being import Being
    from ..entities.item import Item
    from ..engine.hooks import HookSystem
    from ..map.level import Level

from ..engine.hooks import HookType
from ..engine.constants import DamageType
from .damage import apply_damage


class CombatSystem:
    """
    Combat system handling ranged attacks, melee attacks, and reloading.

    Integrates with:
    - Hook system for extensibility
    - Level for LOS and position checks
    - Damage system for resolution
    """

    def __init__(self, hooks: 'HookSystem', level: 'Level'):
        """
        Initialize combat system.

        Args:
            hooks: Hook system reference
            level: Level reference for LOS and positions
        """
        self.hooks = hooks
        self.level = level

    def ranged_attack(
        self,
        attacker: 'Being',
        target: 'Being',
        weapon: 'Item'
    ) -> bool:
        """
        Execute ranged attack with projectile.

        DoomRL ranged combat:
        1. Check weapon can fire (has ammo)
        2. Dispatch ON_FIRE_CHECK hook (can prevent firing)
        3. Consume 1 ammo
        4. Calculate to-hit chance (accuracy + weapon bonus - distance)
        5. Check line of sight
        6. Roll to hit
        7. If hit: roll damage, apply damage, check for explosion
        8. Dispatch ON_FIRE hook

        Args:
            attacker: Being making the attack
            target: Target being
            weapon: Weapon used

        Returns:
            True if target was hit, False if missed or blocked
        """
        # Check weapon can fire
        if not weapon.can_fire():
            return False

        # Dispatch ON_FIRE_CHECK - can prevent firing
        if self.hooks.dispatch(HookType.ON_FIRE_CHECK, attacker, weapon=weapon, target=target):
            return False  # Firing was blocked

        # Consume ammo
        weapon.ammo_current -= 1

        # Calculate distance
        dx = target.position[0] - attacker.position[0]
        dy = target.position[1] - attacker.position[1]
        distance = max(abs(dx), abs(dy))  # Chebyshev distance

        # Calculate to-hit chance
        # Base: 60% + (accuracy + weapon bonus) * 3 - distance * 2
        to_hit = 60 + (attacker.to_hit + weapon.accuracy_bonus) * 3 - distance * 2
        to_hit = max(5, min(95, to_hit))  # Clamp to 5-95%

        # Check line of sight
        if not self.get_line_of_sight(attacker.position, target.position, self.level):
            # Miss due to blocked LOS
            self.hooks.dispatch(HookType.ON_FIRE, attacker, weapon=weapon, target=target, hit=False)
            return False

        # Roll to hit
        roll = random.randint(1, 100)
        hit = roll <= to_hit

        if hit:
            # Roll damage
            raw_damage = weapon.roll_damage()

            # Apply damage
            target_died = apply_damage(target, raw_damage, weapon.damage_type, attacker, self.hooks)

            # Check for explosion
            if weapon.radius > 0:
                from .explosion import create_explosion
                create_explosion(
                    center=target.position,
                    radius=weapon.radius,
                    damage_dice=weapon.damage_dice,
                    damage_type=weapon.damage_type,
                    source=attacker,
                    level=self.level,
                    hooks=self.hooks
                )

            # Dispatch ON_HIT_BEING hook
            self.hooks.dispatch(HookType.ON_HIT_BEING, attacker, target=target, weapon=weapon)

        # Dispatch ON_FIRE hook
        self.hooks.dispatch(HookType.ON_FIRE, attacker, weapon=weapon, target=target, hit=hit)

        return hit

    def melee_attack(
        self,
        attacker: 'Being',
        target: 'Being',
        weapon: Optional['Item'] = None
    ) -> bool:
        """
        Execute melee attack.

        DoomRL melee combat:
        1. Verify target is adjacent (distance <= 1 in all 8 directions)
        2. If no weapon: use fists (1d3 melee damage)
        3. Calculate to-hit (higher base: 75 + to_hit * 3)
        4. Roll to hit
        5. If hit: roll damage, apply damage
        6. Dispatch ON_HIT_BEING hook

        Args:
            attacker: Being making the attack
            target: Target being
            weapon: Melee weapon (optional, uses fists if None)

        Returns:
            True if hit, False if missed
        """
        # Verify adjacent
        dx = abs(target.position[0] - attacker.position[0])
        dy = abs(target.position[1] - attacker.position[1])
        if dx > 1 or dy > 1:
            return False  # Too far for melee

        # Determine damage source
        if weapon:
            damage_dice = weapon.damage_dice
            damage_type = weapon.damage_type
            accuracy_bonus = weapon.accuracy_bonus
        else:
            # Fists or natural weapon
            damage_dice = attacker.natural_weapon if attacker.natural_weapon else "1d3"
            damage_type = DamageType.MELEE
            accuracy_bonus = 0

        # Calculate to-hit (melee is easier than ranged)
        to_hit = 75 + (attacker.to_hit + accuracy_bonus) * 3
        to_hit = max(5, min(95, to_hit))  # Clamp to 5-95%

        # Roll to hit
        roll = random.randint(1, 100)
        hit = roll <= to_hit

        if hit:
            # Roll damage
            from ..entities.item import DiceRoll
            dice = DiceRoll.parse(damage_dice)
            raw_damage = dice.roll()

            # Add strength bonus
            raw_damage += attacker.strength

            # Apply damage
            target_died = apply_damage(target, raw_damage, damage_type, attacker, self.hooks)

            # Dispatch ON_HIT_BEING hook
            self.hooks.dispatch(HookType.ON_HIT_BEING, attacker, target=target, weapon=weapon)

        return hit

    def reload_weapon(
        self,
        being: 'Being',
        weapon: 'Item'
    ) -> bool:
        """
        Reload weapon from inventory ammo.

        DoomRL reload:
        1. Dispatch ON_RELOAD_CHECK hook
        2. Find matching ammo in inventory (by weapon.ammo_type)
        3. Calculate ammo needed
        4. Transfer ammo from inventory
        5. Dispatch ON_RELOAD hook

        Args:
            being: Being reloading
            weapon: Weapon to reload

        Returns:
            True if reload successful, False if no ammo or already full
        """
        # Check if weapon uses ammo
        if not weapon.ammo_type:
            return False

        # Check if already full
        if weapon.ammo_current >= weapon.ammo_max:
            return False

        # Dispatch ON_RELOAD_CHECK - can prevent reload
        if self.hooks.dispatch(HookType.ON_RELOAD_CHECK, being, weapon=weapon):
            return False

        # Find matching ammo in inventory
        ammo_item = None
        for item in being.inventory:
            if item.prototype_id == weapon.ammo_type and item.stack_count > 0:
                ammo_item = item
                break

        if not ammo_item:
            return False  # No ammo available

        # Calculate ammo needed
        ammo_needed = weapon.ammo_max - weapon.ammo_current

        # Transfer ammo
        ammo_transferred = min(ammo_needed, ammo_item.stack_count)
        weapon.ammo_current += ammo_transferred
        ammo_item.stack_count -= ammo_transferred

        # Remove ammo item if depleted
        if ammo_item.stack_count <= 0:
            being.remove_from_inventory(ammo_item)

        # Dispatch ON_RELOAD hook
        self.hooks.dispatch(HookType.ON_RELOAD, being, weapon=weapon, ammo_loaded=ammo_transferred)

        return True

    def get_line_of_sight(
        self,
        start: Tuple[int, int],
        end: Tuple[int, int],
        level: 'Level'
    ) -> bool:
        """
        Check line of sight between two positions.

        Uses simple line iteration to check if all cells are transparent.

        Args:
            start: Starting position (x, y)
            end: Ending position (x, y)
            level: Level to check

        Returns:
            True if LOS is clear, False if blocked
        """
        # Get all cells along line
        line_cells = self.get_line_cells(start, end)

        # Check each cell (except start and end)
        for x, y in line_cells[1:-1]:
            if not level.transparent[x, y]:
                return False  # Blocked by opaque cell

        return True

    def get_line_cells(
        self,
        start: Tuple[int, int],
        end: Tuple[int, int]
    ) -> List[Tuple[int, int]]:
        """
        Get all cells along Bresenham line.

        Args:
            start: Starting position (x, y)
            end: Ending position (x, y)

        Returns:
            List of (x, y) cells along line
        """
        # Bresenham line algorithm
        x0, y0 = start
        x1, y1 = end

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

"""Damage calculation and death handling system."""

from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from ..entities.being import Being
    from ..entities.item import Item
    from ..engine.hooks import HookSystem

from ..engine.constants import DamageType
from ..engine.hooks import HookType


def calculate_damage(
    raw_damage: int,
    damage_type: DamageType,
    target: 'Being',
    weapon: Optional['Item'] = None
) -> int:
    """
    Calculate final damage after armor and resistances.

    Applies DoomRL's damage reduction formula:
    1. Start with raw_damage (from dice roll)
    2. Apply target's armor value (flat reduction)
    3. Apply armor's type-specific protection percentage
    4. Apply target's natural resistances
    5. Floor at 0 (can't heal from damage)

    Args:
        raw_damage: Base damage from weapon/attack
        damage_type: Type of damage (bullet, shrapnel, melee, etc.)
        target: Being receiving damage
        weapon: Weapon dealing damage (optional, for armor protection lookup)

    Returns:
        Final damage after all reductions
    """
    damage = raw_damage

    # Step 1: Apply flat armor reduction
    damage = max(0, damage - target.armor)

    # Step 2: Apply armor protection percentage if target has equipped armor
    from ..entities.player import Player
    if isinstance(target, Player):
        equipped_armor = target.get_equipped_armor()
        if equipped_armor and equipped_armor.protection:
            # Get protection percentage for this damage type
            damage_type_key = damage_type.name.lower()
            protection = equipped_armor.protection.get(damage_type_key, 0)
            # Apply protection: damage * (100 - protection) / 100
            damage = damage * (100 - protection) // 100

    # Step 3: Apply natural resistances
    damage_type_key = damage_type.name.lower()
    resistance = target.resistances.get(damage_type_key, 0)
    damage = damage * (100 - resistance) // 100

    # Floor at 0
    return max(0, damage)


def apply_damage(
    target: 'Being',
    amount: int,
    damage_type: DamageType,
    source: Optional['Being'],
    hooks: 'HookSystem'
) -> bool:
    """
    Apply damage to a being with hook integration.

    Handles:
    1. ON_DAMAGE_CHECK hook (can prevent damage)
    2. GET_DAMAGE_BONUS hook (can modify amount)
    3. Damage calculation with armor/resistances
    4. HP reduction
    5. ON_DAMAGE hook (notify systems)
    6. Armor durability reduction
    7. Death handling if HP <= 0

    Args:
        target: Being receiving damage
        amount: Raw damage amount
        damage_type: Type of damage
        source: Being dealing damage (can be None for environmental damage)
        hooks: Hook system for event dispatch

    Returns:
        True if target died, False otherwise
    """
    # Dispatch ON_DAMAGE_CHECK - can prevent damage
    if hooks.dispatch(HookType.ON_DAMAGE_CHECK, target, damage=amount, damage_type=damage_type, attacker=source):
        return False  # Damage was blocked

    # Dispatch GET_DAMAGE_BONUS - can modify damage
    bonus = 0
    # Note: In full implementation, we'd accumulate bonuses from hooks
    # For Phase 1, we skip this complexity

    # Calculate final damage
    final_damage = calculate_damage(amount, damage_type, target)

    # Apply damage
    target.hp = max(0, target.hp - final_damage)

    # Dispatch ON_DAMAGE hook
    hooks.dispatch(HookType.ON_DAMAGE, target, damage=final_damage, damage_type=damage_type, attacker=source)

    # Reduce armor durability if equipped
    from ..entities.player import Player
    if isinstance(target, Player):
        equipped_armor = target.get_equipped_armor()
        if equipped_armor and equipped_armor.armor_durability > 0:
            equipped_armor.armor_durability -= 1

    # Check for death
    if target.hp <= 0:
        handle_death(target, source, hooks)
        return True

    return False


def handle_death(
    target: 'Being',
    killer: Optional['Being'],
    hooks: 'HookSystem'
) -> None:
    """
    Handle being death.

    Dispatches:
    1. ON_DIE_CHECK hook (can prevent death)
    2. Mark target as dead
    3. ON_DIE hook
    4. ON_KILL hook (if killer is Player)
    5. Award XP and record kill
    6. Drop inventory items on ground

    Args:
        target: Being that died
        killer: Being that killed target (can be None)
        hooks: Hook system for event dispatch
    """
    # Dispatch ON_DIE_CHECK - can prevent death
    if hooks.dispatch(HookType.ON_DIE_CHECK, target, killer=killer):
        # Death was prevented (e.g., resurrection effect)
        target.hp = 1  # Keep alive with minimal HP
        return

    # Mark as dead
    target.dead = True
    target.hp = 0

    # Dispatch ON_DIE hook
    hooks.dispatch(HookType.ON_DIE, target, killer=killer)

    # Handle killer rewards (if killer is Player)
    from ..entities.player import Player
    if isinstance(killer, Player):
        # Dispatch ON_KILL hook
        hooks.dispatch(HookType.ON_KILL, killer, target=target)

        # Record kill
        killer.record_kill(target)

        # Award XP
        if target.xp_value > 0:
            killer.gain_xp(target.xp_value)

    # Drop inventory items
    # Note: In full implementation, we'd need level reference to place items
    # For Phase 1, we just clear inventory (items lost on death)
    target.inventory.clear()

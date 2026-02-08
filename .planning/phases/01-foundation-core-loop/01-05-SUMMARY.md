---
phase: 01-foundation-core-loop
plan: 05
subsystem: systems
tags: [combat, damage, explosions, ranged, melee, reload, ammo, hooks]

# Dependency graph
requires:
  - phase: 01-02
    provides: Entity hierarchy (Being with hp/armor/resistances, Item with damage/ammo)
  - phase: 01-03
    provides: Level with LOS checks and being tracking
  - phase: 01-01
    provides: Hook system and damage types
provides:
  - Complete combat system with ranged/melee/reload
  - Damage calculation with armor/resistance/protection reduction
  - Explosion AOE system with knockback
  - Hook integration for all combat events
affects: [01-06, 01-07, 01-08, phase-02, phase-03]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "CombatSystem class coordinates all combat actions with level/hooks"
    - "calculate_damage applies 3-stage reduction: armor value -> protection % -> resistance %"
    - "apply_damage dispatches ON_DAMAGE_CHECK, ON_DAMAGE, handles death"
    - "handle_death dispatches ON_DIE_CHECK, ON_DIE, ON_KILL, awards XP"
    - "Ranged attacks: LOS check, ammo consumption, accuracy roll, explosion integration"
    - "Melee attacks: adjacency check, natural weapons, strength bonus"
    - "Reload: inventory ammo transfer, stack management"
    - "Explosions: circular radius, distance falloff, LOS blocking, knockback, self-damage"

key-files:
  created:
    - src/systems/damage.py (damage calculation, apply_damage, handle_death)
    - src/systems/combat.py (CombatSystem with ranged/melee/reload/LOS)
    - src/systems/explosion.py (create_explosion, knockback, radius calculations)
  modified:
    - src/systems/__init__.py (exports for combat/damage/explosion)

key-decisions:
  - "Bresenham line-of-sight for both combat and explosions (faithful to original)"
  - "Hit chance formula: 60 + (to_hit + weapon_accuracy) * 3 - distance * 2, clamped 5-95%"
  - "Melee base chance higher (75 vs 60) to reflect easier close combat"
  - "Explosion falloff: damage * (radius + 1 - distance) / (radius + 1)"
  - "Knockback pushes 1 cell away from center, stops at walls/beings"
  - "Self-damage possible for close-range explosives (faithful to original)"
  - "Armor durability reduced by 1 on each damage taken"
  - "Items at explosion center destroyed (faithful to original)"
  - "Python 3.9 compatibility: use Optional/List/Tuple instead of | union syntax"

patterns-established:
  - "CombatSystem(hooks, level) for all combat coordination"
  - "calculate_damage(raw, type, target) -> int for damage reduction"
  - "apply_damage(target, amount, type, source, hooks) -> bool (returns if died)"
  - "create_explosion(center, radius, dice, type, source, level, hooks) -> list[beings]"
  - "Hook dispatch: hooks.dispatch(HookType.X, source, **kwargs)"
  - "Hook parameter naming: 'attacker' not 'source' to avoid conflict with dispatch signature"

# Metrics
duration: 5min 40s
completed: 2026-02-08
---

# Phase 01 Plan 05: Combat System Summary

**Complete combat system: ranged weapons with LOS, melee attacks, damage calculation with 6 types, armor/resistance reduction, ammo management, reloading, and explosive AOE with knockback**

## Performance

- **Duration:** 5 min 40 sec
- **Started:** 2026-02-08T13:08:23Z
- **Completed:** 2026-02-08T13:14:03Z
- **Tasks:** 2
- **Files created:** 3
- **Files modified:** 1

## Accomplishments

- Complete damage calculation engine with 3-stage reduction (armor → protection → resistance)
- Ranged combat with LOS, ammo consumption, accuracy rolls, distance penalties
- Melee combat with adjacency checks, natural weapons, strength bonuses
- Reload system with inventory ammo transfer and stack management
- Explosion system with circular radius, distance falloff, LOS blocking, knockback
- Full hook integration for all combat events (ON_FIRE, ON_HIT, ON_DAMAGE, ON_KILL, ON_DIE)
- Death handling with XP rewards and kill tracking
- Self-damage from close explosions (faithful to original)

## Task Commits

Each task was committed atomically:

1. **Task 1: Damage calculation and ranged/melee combat** - `30e8fb2` (feat)
   - Added calculate_damage with armor/resistance/protection reduction
   - Added apply_damage with ON_DAMAGE_CHECK, GET_DAMAGE_BONUS, ON_DAMAGE hooks
   - Added handle_death with ON_DIE, ON_KILL hooks and XP rewards
   - Added CombatSystem.ranged_attack with LOS, accuracy, ammo consumption
   - Added CombatSystem.melee_attack with adjacency check and natural weapons
   - Added CombatSystem.reload_weapon with inventory ammo transfer
   - Added Bresenham line-of-sight implementation

2. **Task 2: Explosion AOE system** - `f4cd898` (feat)
   - Added create_explosion with circular radius and distance falloff
   - Added apply_knockback to push beings away from blast center
   - Added get_cells_in_radius using Euclidean distance
   - Added has_explosion_los to check wall blocking
   - Fixed Python 3.9 type hint compatibility (Tuple/List/Optional)

3. **Bug fix: Hook parameter conflict** - `eceff55` (fix)
   - Changed 'source' kwarg to 'attacker' to avoid conflict with dispatch signature

## Files Created/Modified

**Created:**
- `src/systems/damage.py` - Damage calculation engine (calculate_damage, apply_damage, handle_death)
- `src/systems/combat.py` - CombatSystem class with ranged/melee/reload/LOS
- `src/systems/explosion.py` - Explosion AOE system with knockback

**Modified:**
- `src/systems/__init__.py` - Added exports for combat/damage/explosion modules

## Decisions Made

**Damage reduction formula:** 3-stage reduction matching DoomRL:
1. Flat armor value subtraction
2. Armor protection percentage by damage type
3. Natural resistance percentage by damage type
Result clamped at 0 (no healing from damage).

**Hit chance formulas:**
- Ranged: 60 + (to_hit + accuracy) * 3 - distance * 2, clamped 5-95%
- Melee: 75 + (to_hit + accuracy) * 3, clamped 5-95%
Melee has higher base to reflect easier close combat.

**Explosion mechanics:**
- Circular radius using Euclidean distance
- Damage falloff: base * (radius + 1 - distance) / (radius + 1)
- LOS blocking by walls (explosions don't go through solid objects)
- Knockback pushes 1 cell away, stops at walls/beings
- Self-damage possible (faithful to original - rockets hurt at close range)
- Items at center destroyed

**Type hint compatibility:** Used Optional/List/Tuple instead of | union syntax for Python 3.9 compatibility.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Fixed Python 3.9 type hint compatibility**
- **Found during:** Task 2 (explosion module import)
- **Issue:** `'Being' | None` syntax requires Python 3.10+, caused TypeError
- **Fix:** Changed all type hints to use `Optional['Being']`, `List[...]`, `Tuple[...]` for Python 3.9 compatibility
- **Files modified:** src/systems/explosion.py, src/systems/combat.py
- **Verification:** All imports successful, tests pass
- **Committed in:** f4cd898 (Task 2 commit)

**2. [Rule 1 - Bug] Fixed hook dispatch parameter conflict**
- **Found during:** Comprehensive verification testing
- **Issue:** hooks.dispatch() signature uses 'source' as positional param, but damage code passed 'source' as kwarg causing "multiple values for argument 'source'" TypeError
- **Fix:** Renamed kwarg from 'source' to 'attacker' in ON_DAMAGE_CHECK and ON_DAMAGE hooks
- **Files modified:** src/systems/damage.py
- **Verification:** All combat tests pass
- **Committed in:** eceff55 (separate bug fix commit)

---

**Total deviations:** 2 auto-fixed (1 blocking compatibility issue, 1 bug)
**Impact on plan:** Essential fixes. Python 3.9 compatibility required for deployment. Hook parameter naming prevented runtime errors. No scope creep.

## Issues Encountered

**Python version compatibility:** System uses Python 3.9 which doesn't support `X | Y` union syntax (added in 3.10). Resolved by using `Optional[X]` from typing module throughout.

**Hook system parameter naming:** dispatch() signature reserves 'source' as positional parameter for the hook trigger. Using 'source' as kwarg caused conflicts. Renamed to 'attacker' for clarity.

Both issues resolved quickly with minimal code changes.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

**Ready for next phase:**
- Combat system fully functional and tested
- All 6 damage types work correctly with armor/resistance reduction
- Ranged combat with LOS and ammo management
- Melee combat with natural weapons
- Reload system transfers ammo from inventory
- Explosions with AOE, falloff, and knockback
- Hook integration for all combat events (extensibility for Phase 4)

**For phase 01-06 (AI & Inventory):**
- AI can use CombatSystem.ranged_attack() and melee_attack()
- Inventory system can check weapon.can_fire() and weapon.ammo_current
- Reload system works with inventory ammo stacks

**For phase 01-07 (Main Loop):**
- Combat actions integrate into turn-based loop
- Death handling removes beings from level
- XP and kill tracking work for player progression

**For phase 01-08 (Integration):**
- All combat hooks ready for trait/perk effects
- Damage types ready for environmental hazards (lava, acid)
- Explosion system reusable for barrels and special effects

**No blockers.** Combat system is complete, tested, and ready for integration.

---
*Phase: 01-foundation-core-loop*
*Completed: 2026-02-08*

## Self-Check: PASSED

All created files exist:
- src/systems/damage.py ✓
- src/systems/combat.py ✓
- src/systems/explosion.py ✓

All commits exist:
- 30e8fb2 (Task 1: damage and combat) ✓
- f4cd898 (Task 2: explosions) ✓
- eceff55 (Bug fix: hook parameters) ✓

Verification tests:
- Armor reduction: 10 -> 7 ✓
- Fire resistance 50%: 10 -> 5 ✓
- Ranged attack consumes ammo: 6 -> 5 ✓
- Reload transfers ammo: 0 -> 8, stack 16 -> 8 ✓
- Explosion radius: 13 cells ✓
- Explosion damages target: 50 -> 34 ✓

All verification tests passed. Combat system fully functional.

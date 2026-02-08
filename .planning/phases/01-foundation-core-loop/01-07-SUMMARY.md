---
phase: 01-foundation-core-loop
plan: 07
subsystem: game-flow, targeting, level-progression
tags: [game-loop, level-manager, targeting, confirmation, narrative-messages]

# Dependency graph
requires:
  - phase: 01-03
    provides: Level, generate_level, FOV, cell system
  - phase: 01-04
    provides: InputHandler, Renderer, MessageLog, HUD, MainMenu, NameEntry
  - phase: 01-05
    provides: CombatSystem (ranged/melee attacks, reload, LOS)
  - phase: 01-06
    provides: MonsterAI, TurnScheduler, InventorySystem
provides:
  - Complete game flow: menu -> name entry -> level 1 -> play -> stairs -> level 25
  - LevelManager for 25-level dungeon progression with narrative messages
  - Tab-targeting system for ranged combat (cycle visible enemies, targeting line)
  - Confirmation prompts for dangerous actions (save/quit, etc.)
  - Bump-attack melee, door opening, and stair descent
  - Player death handling and game over screen
affects: [01-08]

# Tech tracking
tech-stack:
  added: [pyyaml]
  patterns:
    - Game controller wires all subsystems (hook system, registry, combat, AI, scheduler, inventory, level manager)
    - State-based game loop (menu, name_entry, playing, inventory, targeting, finished)
    - YAML-driven narrative messages with level range mapping
    - Bresenham targeting line for ranged combat visualization
    - Confirmation overlay interrupts normal input flow
    - Bump-attack: movement into enemy triggers melee
    - Lazy imports for targeting and confirm modules

# Key decisions made during execution
decisions:
  - Marine starting equipment: pistol (equipped), green armor (equipped), combat knife + 24x 10mm ammo (inventory)
  - Level narrative messages loaded from data/messages.yaml with fallback defaults
  - TargetingSystem sorts visible enemies by Chebyshev distance (closest first)
  - Targeting line rendered as yellow '*' characters via Bresenham algorithm
  - ConfirmationPrompt uses callback pattern for action execution on confirm
  - Game over screen shows player name, death level, turns played, and kill count
  - HUD renders at bottom 2 rows with color-coded HP thresholds
  - Messages render at row 0, map at rows 1-22, HUD at rows 23-24
---

## Summary

Wired all previously built subsystems into a complete, playable game loop. The Game class
in `src/engine/game.py` (736 lines) serves as the main controller, creating and coordinating
HookSystem, DataRegistry, CombatSystem, MonsterAI, TurnScheduler, InventorySystem, and
LevelManager. Complete flow: main menu -> name entry -> level 1 with Marine loadout ->
playing state with movement, bump-attack, door opening, reload, pickup, stairs descent,
inventory, and targeting -> game over on death.

## Files

| File | Status | Lines | Purpose |
|------|--------|-------|---------|
| src/engine/game.py | Modified | 736 | Complete game controller wiring all subsystems |
| src/systems/level_manager.py | New | 224 | Level transitions, 25-level progression, starting equipment |
| data/messages.yaml | New | 19 | Narrative level-enter and death messages |
| src/ui/targeting.py | New | 216 | Tab-targeting with Bresenham line display |
| src/ui/confirm.py | New | 102 | Confirmation prompts for dangerous actions |

## Commits

- 523ad41 feat(01-07): implement game flow, level progression, and targeting
- f5d2acc feat(01-07): add targeting system and confirmation prompts

## Verification

- LevelManager creates level 1, places player with starting equipment (pistol, green armor, knife, ammo)
- Narrative messages work: "He entered level 1 of the Phobos base." / "He entered level 10 of Deimos base."
- TargetingSystem instantiates with correct defaults (active=False, empty targets)
- ConfirmationPrompt instantiates with message and handles y/n input
- All imports resolve cleanly

## Integration Notes

- Game.py uses lazy imports for TargetingSystem and ConfirmationPrompt to avoid circular deps
- Level manager dispatches ON_ENTER_LEVEL/ON_EXIT_LEVEL hooks for trait/module extensibility
- Combat system reference updated when descending stairs (combat.level = new_level)
- Scheduler reset on level transition to register new level's monsters
- Renderer.render_all called with map offset y=1 to leave room for message row

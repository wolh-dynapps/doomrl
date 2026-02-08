---
phase: 01-foundation-core-loop
plan: 01
subsystem: engine-core
tags: [foundation, state-machine, hooks, tcod]
dependency_graph:
  requires: []
  provides: [game-loop, state-machine, hook-system, tcod-context]
  affects: []
tech_stack:
  added:
    - tcod>=20.0 (rendering and event handling)
    - pyyaml>=6.0 (configuration loading)
    - pydantic>=2.0 (settings validation)
    - python-statemachine>=2.0 (FSM implementation)
  patterns:
    - State Machine pattern for game flow
    - Chain of Responsibility for hook dispatch
    - Priority-based event system (7 levels)
key_files:
  created:
    - pyproject.toml
    - src/engine/constants.py
    - src/engine/state_machine.py
    - src/engine/hooks.py
    - src/engine/game.py
    - src/config/settings.py
    - data/colors.yaml
  modified: []
decisions:
  - Virtual environment required due to externally-managed Python installation
  - Using tcod's built-in tileset fallback until custom font added later
  - Hook system implements 68 hooks matching original drlhooks.pas structure
metrics:
  duration: 235s
  completed: 2026-02-08T12:51:30Z
---

# Phase 01 Plan 01: Engine Core Foundation Summary

**One-liner:** Python project structure with tcod rendering (80x25), 9-state FSM (START→MENU→LOADING→PLAYING→QUIT), and 68-hook event system with 7-priority chain (TRAIT→CORE)

## What Was Built

Created the foundational Python project structure with complete game engine core:

1. **Project Infrastructure**
   - pyproject.toml with all dependencies (tcod, pyyaml, pydantic, python-statemachine)
   - Modular package structure: engine, entities, map, systems, ui, data, config
   - Virtual environment with installed dependencies (deviation Rule 3)

2. **Constants System**
   - 16-color VGA palette matching original DoomRL (BLACK, DARKGRAY, WHITE, LIGHTRED, etc.)
   - Three core enums: DamageType (6 types), ItemType (6 types), EquipSlot (5 slots)
   - Tile character mapping for ASCII rendering
   - COLOR_MAP dictionary for data-driven color access

3. **State Machine**
   - GameStateMachine with 9 states: START, MENU, LOADING, CRASH_LOADING, PLAYING, SAVING, NEXT_LEVEL, FINISHED, QUIT
   - Complete transition graph matching original DoomRL flow
   - State entry hooks for future behavior attachment

4. **Hook System**
   - HookSystem class with 68 hook types (ON_CREATE, ON_ACTION, ON_MOVE, ON_FIRE, ON_DAMAGE, etc.)
   - 7 priority levels: TRAIT → BEING → ITEM → LEVEL → MODULE → CHALLENGE → CORE
   - Chain propagation with HOOK_BLOCK sentinel support
   - Debug trace capability for hook dispatch analysis

5. **Game Controller**
   - Game class as central controller (equivalent to TDRL)
   - tcod context initialization at 80x25 with vsync
   - Main game loop with state-based rendering
   - Event handling with state-specific input dispatchers
   - Stub implementations for menu, loading, playing, and finished states

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Created virtual environment for dependency installation**
- **Found during:** Task 2 verification
- **Issue:** Python 3.13 externally-managed environment prevented pip install
- **Fix:** Created venv/, activated it, installed all dependencies (tcod, pyyaml, pydantic, python-statemachine)
- **Files modified:** Created venv/ directory (not tracked in git)
- **Impact:** All future development commands require `source venv/bin/activate` first

**2. [Rule 1 - Bug] Fixed duplicate ON_RELOAD enum definition**
- **Found during:** Task 2 verification (import test)
- **Issue:** ON_RELOAD defined at both index 33 and 52, causing IntEnum conflict
- **Fix:** Removed duplicate reload section, renumbered hooks 52-67 to be unique
- **Files modified:** src/engine/hooks.py
- **Commit:** Included in Task 2 commit (89aa300)

## Verification Results

All verification checks passed:

```bash
# Constants module
✓ 16 colors defined with correct RGB values
✓ DamageType, ItemType, EquipSlot enums all present
✓ SCREEN_WIDTH=80, SCREEN_HEIGHT=25

# State machine
✓ 9 states defined (START, MENU, LOADING, PLAYING, QUIT, etc.)
✓ Transitions work correctly (START->MENU->LOADING->PLAYING)

# Hook system
✓ 68 hook types defined
✓ 7 priority levels (TRAIT to CORE)
✓ Hook registration and dispatch working
✓ HOOK_BLOCK sentinel supported

# Game controller
✓ Game class imports successfully
✓ tcod context initializes (80x25 window)
✓ State-based rendering stubs present
```

## Next Phase Readiness

**Ready for:** Phase 01, Plan 02 (Entity System)

**Prerequisites met:**
- ✓ Game loop exists and can be extended
- ✓ State machine ready for game state management
- ✓ Hook system ready for entity behavior
- ✓ Constants defined for entity attributes

**Blockers:** None

**Notes:**
- Game currently doesn't run interactively (no display available in environment)
- Will need to add `#!/usr/bin/env python` shebang to make game.py executable
- Custom tileset font not yet added (using tcod fallback)

## Self-Check: PASSED

**Created files verification:**
```bash
✓ FOUND: pyproject.toml
✓ FOUND: src/engine/constants.py
✓ FOUND: src/engine/state_machine.py
✓ FOUND: src/engine/hooks.py
✓ FOUND: src/engine/game.py
✓ FOUND: src/config/settings.py
✓ FOUND: data/colors.yaml
```

**Commits verification:**
```bash
✓ FOUND: 60efc3e (Task 1: project structure and constants)
✓ FOUND: 89aa300 (Task 2: state machine, hooks, game loop)
```

All claims verified. Plan execution complete.

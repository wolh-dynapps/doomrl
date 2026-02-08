# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-02-08)

**Core value:** A fully playable DoomRL experience — a player can start a new game and play a complete run from start to finish with all original content working correctly.
**Current focus:** Phase 1 - Foundation & Core Loop (CHECKPOINT — awaiting human verification)

## Current Position

Phase: 1 of 4 (Foundation & Core Loop)
Plan: 8 of 8 in current phase (all plans executed)
Status: Awaiting human verification (01-08 Task 3 checkpoint)
Last activity: 2026-02-08 — Completed 01-08-PLAN.md (Save/Load and Mortem)

Progress: [██████████] 100% (code complete, pending verification)

## Performance Metrics

**Velocity:**
- Total plans completed: 8
- Average duration: 4.3 minutes
- Total execution time: 0.57 hours

**By Phase:**

| Phase | Plans | Total | Avg/Plan |
|-------|-------|-------|----------|
| 01 | 8 | 34.4m | 4.3m |

**Recent Trend:**
- Last 5 plans: 01-04 (4.1m), 01-05 (5.7m), 01-06 (2.5m), 01-07 (5.0m), 01-08 (4.5m)
- Trend: Consistent velocity (~4-5min average)

*Updated after each plan completion*

## Accumulated Context

### Decisions

Decisions are logged in PROJECT.md Key Decisions table.
Recent decisions affecting current work:

- Python 3 over other languages for maintainability and developer pool
- tcod for rendering to leverage roguelike-specific features
- YAML/JSON over embedded Lua for human-readable data files
- Full rewrite over incremental due to lack of Pascal-Python bridge
- Virtual environment required for dependency isolation (externally-managed Python)
- 68-hook event system with 7 priority levels matching original architecture
- Python dataclasses for entities (clean, type-safe, minimal boilerplate)
- Pydantic v2 for YAML validation (strong typing, clear error messages)
- Factory pattern for YAML→entity conversion (from_data methods)
- Registry pattern for centralized content lookup
- tcod.constants.FOV_RESTRICTIVE for shadowcasting algorithm
- tcod.path.SimpleGraph for pathfinding (cardinal=2, diagonal=3 costs)
- Numpy arrays with order='F' (column-major) for tcod compatibility
- BSP settings: depth=5, min room 6x6, max ratio 1.5
- 5-12 monsters per level, 3-8 items per level
- Dim explored tiles by halving RGB values
- Simple round-robin turn scheduler with energy accumulator (not complex priority queue)
- Lazy imports for combat system to handle parallel plan execution
- Ammo stacking on pickup when matching type found in inventory
- Bresenham line-of-sight for ranged combat and explosions
- Hit chance formula: 60 + (to_hit + accuracy) * 3 - distance * 2, clamped 5-95%
- Melee base chance 75% (vs 60% ranged) for easier close combat
- Explosion falloff: damage * (radius + 1 - distance) / (radius + 1)
- Self-damage from close explosions (faithful to original)
- Python 3.9 compatibility: Optional/List/Tuple instead of | union syntax
- YAML-driven narrative messages with level range mapping (phobos/deimos/hell/final)
- Tab-targeting sorts by Chebyshev distance, closest first
- ConfirmationPrompt callback pattern for dangerous action execution
- JSON save format with version migration pipeline
- Atomic save writes (tempfile + os.replace)
- Delete-on-load for permadeath enforcement
- Crash auto-save separate from regular save

### Pending Todos

- Human verification of complete game loop (01-08 Task 3 checkpoint)

### Blockers/Concerns

**Pre-Phase 1 validation needed:**
- Research suggests verifying tcod and pygame.mixer versions on PyPI for 2026 compatibility
- Recommend 1-day spike for tcod console rendering before committing to architecture
- Recommend 1-day spike for pygame.mixer audio to confirm no tcod conflicts

## Session Continuity

Last session: 2026-02-08
Stopped at: All 8 plans of Phase 1 complete. Awaiting human verification (01-08 Task 3 checkpoint).
Resume file: .planning/phases/01-foundation-core-loop/01-08-PLAN.md

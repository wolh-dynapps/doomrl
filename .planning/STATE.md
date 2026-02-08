# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-02-08)

**Core value:** A fully playable DoomRL experience — a player can start a new game and play a complete run from start to finish with all original content working correctly.
**Current focus:** Phase 1 - Foundation & Core Loop

## Current Position

Phase: 1 of 4 (Foundation & Core Loop)
Plan: 6 of 8 in current phase
Status: In progress
Last activity: 2026-02-08 — Completed 01-05-PLAN.md (Combat System) and 01-06-PLAN.md (AI Scheduler and Inventory)

Progress: [████████░░] 75%

## Performance Metrics

**Velocity:**
- Total plans completed: 6
- Average duration: 4.1 minutes
- Total execution time: 0.41 hours

**By Phase:**

| Phase | Plans | Total | Avg/Plan |
|-------|-------|-------|----------|
| 01 | 6 | 24.9m | 4.1m |

**Recent Trend:**
- Last 5 plans: 01-02 (6.0m), 01-03 (5.6m), 01-04 (4.1m), 01-05 (5.7m), 01-06 (2.5m)
- Trend: Consistent velocity (~4-6min average)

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

### Pending Todos

None yet.

### Blockers/Concerns

**Pre-Phase 1 validation needed:**
- Research suggests verifying tcod and pygame.mixer versions on PyPI for 2026 compatibility
- Recommend 1-day spike for tcod console rendering before committing to architecture
- Recommend 1-day spike for pygame.mixer audio to confirm no tcod conflicts

## Session Continuity

Last session: 2026-02-08
Stopped at: Plans 01-05 and 01-06 complete (Combat System, AI Scheduler, and Inventory), ready for Wave 4 (01-07, 01-08)
Resume file: .planning/phases/01-foundation-core-loop/01-07-PLAN.md

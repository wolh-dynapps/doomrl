---
phase: 01-foundation-core-loop
plan: 08
subsystem: save-load, mortem
tags: [save, load, permadeath, crash-recovery, mortem, death-report]

# Dependency graph
requires:
  - phase: 01-07
    provides: Complete game flow, level manager, targeting
provides:
  - JSON save/load with single slot and delete-on-load permadeath
  - Version migration pipeline (empty for v1.0.0, infrastructure ready)
  - Crash recovery auto-save on exception
  - Death mortem report matching original DoomRL format
  - Mortem file saved to disk
  - Complete game loop: start -> play -> save/quit -> load/continue -> die -> mortem
affects: []

# Tech tracking
tech-stack:
  added: []
  patterns:
    - Atomic file writes (temp file + os.replace) for save integrity
    - Version migration registry pattern for forward-compatible saves
    - Full entity serialization to JSON (player, level, items, beings)
    - Mortem text formatter with scrolling display

# Key decisions made during execution
decisions:
  - JSON over pickle for save serialization (security)
  - Atomic writes via tempfile + os.replace for data integrity
  - Version field in saves for future migration support
  - Major version mismatch = incompatible save (reject gracefully)
  - Crash save separate from regular save (doesn't overwrite)
  - Mortem text saved to mortem/{name}_{timestamp}.txt
  - Score formula: kill_count * 10 + deepest_level * 100 + experience
  - Play time estimated from turn count (~2s per turn)
---

## Summary

Implemented the final piece of Phase 1: save/load with permadeath enforcement and death
mortem reports. SaveSystem serializes complete game state (player, level cells, beings,
items, equipment, messages) to JSON with atomic writes. Single save slot with delete-on-load
enforces permadeath. Version migration pipeline is in place for future save format changes.
Crash recovery auto-saves on exception before re-raising. MortemGenerator produces formatted
death reports with player stats, equipment, inventory, kill breakdown, and cause of death,
matching the original DoomRL mortem format. Game.py updated with crash wrapper, save-and-quit
flow, Continue/Recover menu options, and scrollable mortem screen.

## Files

| File | Status | Lines | Purpose |
|------|--------|-------|---------|
| src/systems/save_load.py | New | 400 | JSON save/load with permadeath and crash recovery |
| src/systems/mortem.py | New | 224 | Death mortem report generator |
| src/engine/game.py | Modified | 900+ | Integrated save/load, mortem, crash recovery |

## Commits

- f5e94c8 feat(01-08): implement save/load with permadeath and death mortem

## Verification

- Save creates JSON file, load reads and deletes it (permadeath enforced)
- Crash save writes to separate file, loadable from menu
- Version migration pipeline works (defaults to 1.0.0 for versionless saves)
- Version compatibility: same major = compatible, different = rejected
- Full round-trip serialization: player, level, items, beings all restored correctly
- Mortem generates formatted report with all sections
- Score calculation works: 1040 points for test case

## Integration Notes

- Game.run() wrapped in try/except for crash recovery
- Menu dynamically shows "Continue" when save exists, "Recover Crash Save" when crash save exists
- Mortem screen supports scrolling (SPACE to page down) for long reports
- Save file deleted on player death (permadeath)
- Messages serialized for continuity on load (last 20 messages)

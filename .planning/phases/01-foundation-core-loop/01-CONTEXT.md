# Phase 1: Foundation & Core Loop - Context

**Gathered:** 2026-02-08
**Status:** Ready for planning

<domain>
## Phase Boundary

A player can start a new game, move through procedurally generated levels, fight enemies with weapons and ammo, manage inventory, die and see why, and save/load their progress. This is the minimal playable DoomRL experience — no classes, traits, special levels, challenge modes, or audio. Character progression (Phase 2), full content (Phase 3), and polish/modding (Phase 4) come later.

</domain>

<decisions>
## Implementation Decisions

### Input & Controls
- Support all three movement input methods: vi keys (hjkl/yubn), numpad, and arrow keys
- Tab-targeting for ranged weapons — tab cycles visible enemies, shows targeting line, fire confirms (faithful to original)
- Match original DoomRL confirmation prompts for dangerous actions exactly
- Keybindings should be rebindable from the start — build a keybinding config system from day one

### Display & HUD
- Classic 80x25 console dimensions — fixed, not resizable
- Match original message log behavior — recent messages at top, 'more' prompt on overflow, scrollable history
- FOV rendering matches original: visible tiles bright, explored-but-unseen tiles dimmed, unexplored tiles black
- Exact original 16-color palette assignments — port color definitions faithfully from source

### Game Flow & Pacing
- New game flow for Phase 1: name entry only, everyone plays as generic Marine (class selection comes in Phase 2)
- Full mortem on death — port the original mortem format (cause of death, detailed kills list, equipment, run stats)
- Single save slot, save-and-quit — save deleted on load, permadeath enforced, no save scumming
- Match original level-enter narrative messages (e.g., "He entered level 2 of the Phobos base.")

### Data Format & Fidelity
- YAML for all game data files (monsters, items, weapons, armor definitions)
- Exact numeric values from original Lua data — port all stats faithfully (HP, damage, speed, dice notation, etc.)
- Minimum viable content set for Phase 1: ~5-8 basic monsters (Former Human, Sergeant, Imp, Demon, Cacodemon) and ~10 basic weapons/armors
- Build a Python event/hook system similar to the original Lua hook chain — preserves extensible architecture for Phase 4 modding

### Claude's Discretion
- Exact tcod console/rendering setup and initialization
- Internal architecture (ECS vs class hierarchy vs other patterns)
- Save file format (pickle, JSON, custom binary, etc.)
- Procedural generation algorithm details (BSP, cellular automata, etc.)
- Performance optimization decisions
- Error handling and crash recovery implementation

</decisions>

<specifics>
## Specific Ideas

- The overarching philosophy is **faithful port** — when in doubt, match what the original DoomRL did
- DoomRL's original feel should be preserved: same console size, same colors, same messages, same stats
- The hook/event system should be built from the start to avoid a major refactor when modding arrives in Phase 4
- Keybinding config from day one — don't hardcode and refactor later

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope

</deferred>

---

*Phase: 01-foundation-core-loop*
*Context gathered: 2026-02-08*

# DoomRL Python 3 Port

## What This Is

A faithful Python 3 rewrite of DoomRL (DRL), an open-source roguelike game originally written in FreePascal with Lua 5.1 scripting. The port preserves all gameplay mechanics, content, and both rendering modes (console ASCII and graphical tiles) while moving to a modern, maintainable Python codebase. Game content data moves from Lua tables to YAML/JSON configuration files.

## Core Value

A fully playable DoomRL experience — a player can start a new game and play a complete run from start to finish with all original content working correctly.

## Requirements

### Validated

- Game engine exists in FreePascal with state machine architecture (DSStart, DSMenu, DSLoading, DSPlaying, DSQuit)
- Entity hierarchy: TThing → TBeing → TPlayer, TItem with Lua-scriptable properties
- Level system: 2D cell grid with FOV, pathfinding, fluids, explosions
- 68+ hook system for game events chaining through Trait→Being→Item→Level→Module→Challenge→Core
- Content definitions: monsters, items, weapons, armor, traits, perks, assemblies, challenge modes, classes
- Procedural level generation with room templates and special level scripts
- Module system for mods with meta.lua and main.lua per module
- Save/load system with player and level serialization
- Both console (ASCII) and graphical (tiles) rendering modes
- Sound/music via FMOD (Windows) and SDL (Linux/macOS)
- WAD archive system for packaging content
- God mode / debug tools (F1 Lua console, F2-F8 debug commands)
- Mortem (death report) and memorial generation

### Active

- [ ] Rewrite game engine in Python 3 using tcod for rendering
- [ ] Convert all game content from Lua tables to YAML/JSON
- [ ] Port entity system (Thing/Being/Player/Item hierarchy)
- [ ] Port level system (map, FOV, pathfinding, generation)
- [ ] Port hook/event system for game mechanics
- [ ] Port all content (monsters, items, weapons, armor, traits, perks, assemblies)
- [ ] Port procedural level generation and special levels
- [ ] Port module/mod system to Python-based modules
- [ ] Implement save/load serialization
- [ ] Port both console and graphical rendering via tcod
- [ ] Port audio system (sound effects and music)
- [ ] Replace WAD system with ZIP archives
- [ ] Port combat mechanics, damage types, resistances
- [ ] Port UI views (inventory, character screen, menus, HUD)
- [ ] Port mortem/memorial system

### Out of Scope

- Steam Workshop integration — platform-specific, not needed for the port
- IDEA encryption for WADs — replaced by simpler ZIP archives
- Perl utility scripts (danger_report.pl, item_report.pl) — can be rewritten later if needed
- Lua 5.1 runtime embedding — content moves to YAML/JSON, scripting to Python
- fpcvalkyrie dependency — its functionality (vnode, vluasystem, vrltools, vpath, vtig) gets reimplemented in Python or replaced by tcod equivalents

## Context

- DoomRL is a well-established roguelike (codebase since 2002) with a devoted player community
- The FreePascal + Lua architecture is functional but hard to maintain — few developers are proficient in both
- Python 3 with tcod is a well-supported combination for roguelike development
- tcod provides built-in FOV, pathfinding, console rendering, and tileset support — covering much of what fpcvalkyrie provides
- The game has ~68 hook types for event dispatch — this is the backbone of game mechanics and must be faithfully ported
- Content is extensive: dozens of monsters, weapons, armor pieces, traits, perks, assemblies, special levels, challenge modes, and classes
- The original uses OpenGL 3 + SDL3 for graphical mode — tcod handles this natively
- Sound uses FMOD on Windows, SDL on Linux — Python's pygame.mixer or similar can unify this

## Constraints

- **Gameplay fidelity**: All original mechanics must work identically — damage calculations, AI behavior, level generation patterns, trait/perk effects
- **Content completeness**: Every monster, item, weapon, trait, perk, assembly, challenge, and class from the original must be present
- **Python 3.10+**: Target modern Python with type hints, dataclasses, match statements
- **tcod**: Primary rendering and roguelike utility library — no custom OpenGL
- **YAML/JSON content**: Game data in human-readable config files, not embedded in code
- **Cross-platform**: Must work on Windows and Linux (macOS nice-to-have)

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Python 3 over other languages | Maintainability is the primary goal; Python has the largest developer pool and roguelike ecosystem | -- Pending |
| tcod for rendering | Purpose-built for roguelikes; handles console + tiles, FOV, pathfinding out of the box | -- Pending |
| YAML/JSON over embedded Lua | Separates data from code; human-readable; easy for modders | -- Pending |
| ZIP archives over WADs | Standard format; no custom encryption needed; Python stdlib support | -- Pending |
| Full rewrite over incremental | Pascal→Python has no bridge path; clean rewrite is more maintainable than hybrid | -- Pending |

---
*Last updated: 2026-02-08 after initialization*

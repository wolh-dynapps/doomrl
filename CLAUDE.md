# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

DRL (formerly DoomRL) is an open-source roguelike game written in FreePascal with Lua 5.1 scripting. Version 0.10.x. The codebase dates back to 2002. It uses the **fpcvalkyrie** engine library (expected at `../fpcvalkyrie/` as a sibling directory).

## Build Commands

**Prerequisites:** Lua 5.1 (`lua5.1` in PATH), FreePascal compiler (`fpc` in PATH). On Linux, set `OS = "LINUX"` and `VALKYRIE_ROOT` in a `config.lua` at the repo root (see `config-linux.lua`).

```bash
# Build everything (compile Pascal + create WADs + package)
lua5.1 makefile.lua all

# Build just the WADs (from bin/ directory)
cd bin && makewad

# Build low-quality or high-quality packages separately
lua5.1 makefile.lua lq
lua5.1 makefile.lua hq
```

For VS Code: open `drl.code-workspace`, use `Ctrl+Shift+B` to build `drl.exe` (debug). The workspace includes `src/`, `bin/data/`, and `../fpcvalkyrie/src` folders.

For Lazarus IDE: open `src/drl.lpi` or `src/makewad.lpi`.

## Architecture

### Pascal Engine (src/)

The engine is a state machine driven by `TDRL` (in `drlbase.pas`), initialized from `drl.pas`:

- **Entry point:** `drl.pas` — parses CLI args, creates `TDRL`, manages module selection and restart loop
- **Core game:** `drlbase.pas` (`TDRL` class) — state machine (`DSStart`→`DSMenu`→`DSLoading`→`DSPlaying`→`DSQuit`), main game loop, coordinates all subsystems
- **Entity hierarchy:** `dfthing.pas` (`TThing`) → `dfbeing.pas` (`TBeing`) → `dfplayer.pas` (`TPlayer`); `dfitem.pas` (`TItem`)
- **Level/Map:** `dflevel.pas` (`TLevel`) — map management, vision, pathfinding, explosions; `dfmap.pas` (`TMap`) — 2D cell grid
- **Data types:** `dfdata.pas` — constants, enums (`TItemType`, `TDamageType`, `TEqSlot`), item property structures
- **Lua bridge:** `drlua.pas` (`TDRLLua`) — registers Pascal objects to Lua, loads WAD content, manages Lua module execution
- **Hook system:** `drlhooks.pas` — 68+ event hooks that chain through Trait→Being→Item→Level→Module→Challenge→Core
- **Views (UI):** `drl*view.pas` files — layer-based UI (push/pop stack pattern). Key views: `drlplayerview.pas` (inventory/character), `drlmainmenuview.pas`, `drlhudviews.pas`
- **Module system:** `drlmodule.pas` — discovers/loads game modules from `bin/modules/*.module/` directories or `.wad` files
- **Compiler directives:** `drl.inc` — `{$MODE OBJFPC}`, `{$INTERFACES CORBA}`, platform-specific optimizations

### Lua Game Content (bin/data/)

Almost all game content is data-driven through Lua:

- **`bin/data/core/`** — Engine-level Lua infrastructure: `being.lua`, `item.lua`, `level.lua`, `player.lua` (entity behavior), `generator.lua` (procedural generation toolkit), `blueprints.lua` (prototype validation), `aitk.lua` (AI toolkit), `mortem.lua` (death/memorial)
- **`bin/data/drl/`** — DRL-specific content: `beings.lua` (monster definitions), `items/` (weapons/armor), `levels/` (special level scripts), `traits.lua`, `perks.lua`, `assemblies.lua` (character progression), `challenge.lua`, `klass.lua` (classes), `generator.lua`/`generators.lua`/`rooms.lua` (level generation)
- **`bin/data/drlhq/`** and **`bin/data/drllq/`** — High-quality and low-quality asset-specific overrides

### Pascal↔Lua Data Flow

1. Lua calls `register_being`, `register_item`, etc. to define content as Lua tables
2. Pascal creates instances via `TItem.Create("id")` / `TBeing.Create("id")` which read Lua tables through `LuaLoad`
3. At runtime, Pascal invokes Lua hooks (`CallHook`, `ProtectedCall`) for behavior — hooks propagate through a priority chain

### WAD System

- `makewad.pas` — creates encrypted WAD archives (IDEA encryption) packaging Lua, graphics, sounds, music → produces `core.wad` and `drl.wad`
- `drlwad.pas` — creates unencrypted module WADs
- WADs are loaded by `drlua.pas` which extracts, decompresses, and registers content with the Lua system

### fpcvalkyrie Dependency

Located at `../fpcvalkyrie/` (same branch as DRL). Provides: `vnode` (object hierarchy), `vluasystem` (Lua integration), `vio*` (I/O abstraction for console/graphics), `vrltools` (roguelike utilities — coordinates, dice, vision), `vdf` (WAD/data file management), `vpath` (A* pathfinding), `vtig` (text UI framework).

### Module System

Modules live in `bin/modules/[name].module/` with `meta.lua` (id, name, version, dependencies) and `main.lua`. The `classic.module` serves as a template. Modules can override core content.

## Testing and Debugging

No formal test framework exists. Development testing uses:

- **God mode:** Run with `--god` flag to load `bin/godmode.lua` which provides:
  - F1: Lua console, F2: regen level, F3: teleport to stairs, F4: next level
  - F5: toggle visibility, F6: give equipment, F7: random teleport, F8: add XP
  - Shift+F8: kill all monsters, Backspace: heal
- **Lua console** (F1 in god mode): inspect/modify state at runtime (e.g., `=player.eq.weapon.ammo`, `player:exit(27,0.1)`)

## Key Constraints

- Lua 5.1 specifically is required (not 5.2+) — DRL references the DLL by name and uses 5.1-specific env-table features
- Sound/music assets are not in the repo — must be copied from DRL binary distribution
- The `bin/` directory is both the build output and runtime directory

---

## Python 3 Port (branch: `python3-conversion`)

Python 3 port using tcod for rendering and YAML for data. Planning docs in `.planning/`.

### Run Commands

```bash
# Run game
cd /home/olhasquew/doomrl && venv/bin/python3 -m src.engine.game

# Run tests (always run after changes)
venv/bin/python3 -m pytest tests/ -v
```

### Architecture

- **Entities**: `src/entities/` — `Thing` → `Being` → `Player`; `Item`
- **Systems**: `src/systems/` — `combat.py`, `ai.py`, `scheduler.py`, `inventory.py`, `level_manager.py`, `save_load.py`, `mortem.py`
- **UI**: `src/ui/` — `renderer.py`, `input_handler.py`, `messages.py`, `hud.py`, `menu.py`, `targeting.py`, `confirm.py`, `inventory_screen.py`
- **Engine**: `src/engine/` — `game.py` (main controller), `hooks.py`, `state_machine.py`, `constants.py`
- **Data**: `src/data/` — `registry.py`, `models.py` (Pydantic v2)
- **Map**: `src/map/` — `level.py`, `generator.py`, `cell.py`, `fov.py`
- **Config**: `src/config/` — `settings.py`, `keybindings.py`

### Input Handling

- Keybindings defined in `data/keybindings.yaml`, loaded by `src/config/keybindings.py`
- `InputHandler` (`src/ui/input_handler.py`) translates tcod events to `GameCommand` dataclasses based on `InputMode`
- Name entry uses `KeyDown` → `_keysym_to_char()` conversion (not `TextInput` events — unreliable on WSL2)
- `game.py:_handle_name_entry_input` filters to `KeyDown` only to prevent double character input

### Testing Requirements

- Tests live in `tests/` — **always update tests when changing code**
- Run: `venv/bin/python3 -m pytest tests/ -v`
- Test files: `test_entities.py`, `test_map.py`, `test_systems.py`, `test_ui.py`, `test_game_flow.py`
- Fixtures in `tests/conftest.py` (shared `registry`, `player`, `level_with_player`)

### Key Constraints (Python Port)

- Python 3.9 compat: use `Optional[X]` not `X | None`
- Use `tcod.console.Console` (not deprecated `tcod.Console`)
- `sprite_color` is already an RGB tuple `(r, g, b)` — don't map it through color name lookups
- `Being.x`/`Being.y` set dynamically by `Level.add_being()`, not dataclass fields
- Must call `registry.load_all(Path('data'))` before creating Level objects
- Font loading: fallback uses system TTF (`/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf`)

# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

DRL ("DoomRL"), a roguelike by ChaosForge, GPL 2.0. It is a two-language codebase:

- **Free Pascal engine** in `src/` (units prefixed `df*` = legacy game core, `drl*` = newer UI/views/IO). Built on the separate **fpcvalkyrie** library, which must be checked out as a sibling directory (`../fpcvalkyrie/`) or pointed to by `FPCVALKYRIE_ROOT`, on the same branch/release as this repo.
- **Lua 5.1 game content/rules** in `bin/data/`. Lua 5.1 is mandatory (the engine binds to the 5.1 DLL and relies on 5.1 env-table semantics; do not use newer Lua features). The `.luarc.json` allows `+=`, `-=`, `*=`, `/=` as nonstandard symbols.

`old/` is dead code (previous Makefile.fpc/units); ignore it. `bin/` is the runtime working directory (config, wads, data), not just build output.

## Build and run

No test suite or linter is wired up. Builds are driven by Lua scripts run with `lua5.1`:

```
lua5.1 makefile.lua           # default build (see valkyrie's scripts/lua_make.lua for the command dispatcher)
lua5.1 makefile.lua lq|hq|all # package low/high quality asset sets; `all` also builds the installer/bundle
```

`makefile.lua` loads `config.lua` (optional, e.g. copy/adapt `config-linux.lua` or `config-windows.lua` to set `VALKYRIE_ROOT` and `OS`) and `$VALKYRIE_ROOT/scripts/lua_make.lua`. Its `pre_build` step generates `src/version.inc` from `bin/version.txt` plus the git revision. `makefile.commands` also has `jhc`, `jhc_demo`, `drl_mod` (Jupiter Hell Classic / module builds).

Manual two-step build, from the IDEs (Lazarus `src/drl.lpi`, `src/makewad.lpi`; or VS Code via `drl.code-workspace` and `src/.vscode/tasks.json`):

1. Build `makewad`, then run it **from `bin/`**. This creates `core.wad` and `<module>.wad`.
2. Build `drl` (`src/drl.lpi`, main file `src/drl.pas`) and run with working directory `bin/`.

`makewad [module] [qualitypack|list.txt]`: module defaults to `drl`; the second arg is either an asset pack (`drlhq`/`drllq`, adds `audio.lua` + sound/music) or a `.txt` file list like `bin/demo.txt` (lua-only wad with specific files). It also writes `dkey.inc`, the key the engine uses to decrypt the module wad, so a rebuilt wad and rebuilt `drl` binary must match.

Known gotcha (from README): rebuilding `drl` after the wads exist can fail; clean build folders, then rebuild makewad, wads, and drl in that order.

Debug builds read the Lua straight from the module and compile it at launch, so for Lua-only changes you generally only need to relaunch (or rebuild the wad for a packaged run). Run with `-god` to enable `bin/godmode.lua` keybindings (F2 regenerate level, F3/F4 teleport, F6 gear, etc.). In game, **F1** opens a Lua console: run statements directly (`player:exit(27,0.1)`, `player.inv:add("nuke")`) or prefix `=` to print a value (`=player.eq.weapon.ammo`). `-console` / `-graphics` override the `Graphics` setting in `bin/config.lua`.

## Architecture

### Module system (the key to the Lua side)

Content is organized as **modules**, each a Lua namespace loaded via `require("<module>:<file>")`, with a `meta.lua` declaring `id`, `load_priority`, `base_required`, `is_base`, and save compatibility:

- `bin/data/core/` — the engine-level Lua framework (`core:`), packed into `core.wad`: `main.lua` requires the rest. It defines the `register_*` machinery (`core.register_storage`) used by all content, plus generator (BSP, level building), `being`/`item`/`thing`/`player`/`level` classes, AI toolkit (`aitk`), blueprints, UI, and mortem.
- `bin/data/drl/` — the base game module (`drl:`, `is_base = true`, load priority 1000). `drl/main.lua` declares the module version (`VERSION_MODULE`, `VERSION_MODULE_SAVE`) and `require`s everything in dependency order: generators, rooms, cells, traits, ai, beings, ranks, challenge, assemblies, klass, perks, items, levels.
- `bin/data/drlhq/` and `bin/data/drllq/` — asset-quality overlays (audio/music) layered on `drl` (`base_required = "drl"`, `save_agnostic = true`).
- `bin/modules/` — where third-party/external module wads are dropped; `classic.module` is a bundled example. `bin/data/jhc/` (Jupiter Hell Classic) is referenced by `makefile.lua`, but not checked into this tree.

Content is declared via `register_being`, `register_item`, `register_cell`, `register_perk`, `register_trait`, `register_level`, etc. (the full list of such globals lives in `bin/data/.luarc.json`'s `diagnostics.globals`). New game objects are generally added by calling these from the relevant `drl/*.lua` file, and new files must be `require`d from `drl/main.lua`, and also covered by the makewad globs (`*.lua`, `items/*.lua`, `levels/**.lua`) or, for `demo.txt`-style builds, listed explicitly.

### Pascal side

- `src/drl.pas` is the program entry; `drlmodule.pas` loads/orders modules and wads; `drlua.pas` exposes engine classes (`being`, `item`, `level`, `player`, `ui`, ...) to Lua.
- `df*.pas` (`dfbeing`, `dfitem`, `dflevel`, `dfmap`, `dfplayer`, `dfthing`, `dfdata`, `dfhof`) are the simulation objects that mirror the Lua classes. Lua scripts subclass/extend them, so a change to an object's API usually needs edits on both sides, in `drlua.pas` and the Lua `core/` files.
- `drl*view.pas` are the UI screens; `drlio`/`drlgfxio`/`drltextio` abstract the graphics (SDL3 tiles) vs. console renderers; `drlaudio` does sound (FMOD on Windows, SDL elsewhere); `drlhooks` is the Lua hook dispatch layer.
- Lua scripts are packed into wads compressed and (for modules) IDEA-encrypted, so you cannot inspect shipped wad contents as plain text, so edit the sources under `bin/data/`.

### Assets

`bin/data/drl/graphics`, `ascii`, `fonts`, `help` and the `drlhq`/`drllq` sound/music directories are packed by makewad. Original game sounds/music are not in the repo (they come from the downloadable binary release; see README "Setting up the source folders"). Windows runtime DLLs live in `ext/windows/`.

## Versioning

Game/engine version is in `bin/version.txt` and `bin/version_api.txt`; the Lua-side module version and save-compat version are separately declared in `bin/data/drl/main.lua`.

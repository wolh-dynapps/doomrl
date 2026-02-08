# Codebase Structure

**Analysis Date:** 2026-02-08

## Directory Layout

```
doomrl/
├── src/                    # All Pascal source code (51 .pas files)
├── bin/                    # Compiled binary, data, and module files
│   ├── data/               # Game assets and Lua scripts
│   │   ├── core/           # Core game scripts (Lua blueprints, level generation)
│   │   ├── drl/            # Main module assets (graphics, sound, fonts, help, items)
│   │   ├── drllq/          # Low-quality sound/music
│   │   └── drlhq/          # High-quality sound/music
│   └── modules/            # Installable modules (classic.module, etc.)
├── ext/                    # External tools/libraries
│   └── windows/            # Windows-specific external tools
├── install/                # Installation resources
├── old/                    # Legacy/deprecated code
├── .planning/              # GSD analysis documents
├── config.lua              # Main configuration template
├── makefile.lua            # Build system (lua-based, calls FPC)
├── drl.code-workspace      # VS Code workspace configuration
└── README.md               # Project documentation
```

## Directory Purposes

**src/ (Source Code):**
- Purpose: All FreePascal/Object Pascal source files
- Contains: Game engine, logic, rendering, UI, scripting integration
- Key files: Listed below by category

**bin/data/core/ (Core Game Data):**
- Purpose: Lua scripts that define game mechanics and content
- Contains: Being definitions, item blueprints, level generation, player mechanics
- Key files:
  - `being.lua` - Enemy/NPC definitions
  - `blueprints.lua` - Item/Being property templates
  - `generator.lua` - Dungeon generation
  - `item.lua` - Item mechanics and properties
  - `level.lua` - Level generation and properties
  - `main.lua` - Game initialization and main hooks

**bin/data/drl/ (Main Module Assets):**
- Purpose: Game assets bundled in WAD files
- Contains: Graphics, sounds, help text, sprite maps

**bin/modules/classic.module/ (Modular Content):**
- Purpose: Optional game modules (variants, expansions)
- Contains: Module-specific Lua and assets

**ext/windows/ (Windows-Specific):**
- Purpose: Windows console tools and libraries
- Used by: Build process on Windows platform

**install/ (Installation Resources):**
- Purpose: Installation scripts and configuration
- Contains: Shell scripts for Linux/Unix setup

## Key File Locations

**Entry Points:**
- `src/drl.pas`: Main program entry point - initializes game and runs main loop
- `src/makewad.pas`: Utility to compile Lua scripts and assets into WAD files

**Configuration:**
- `config.lua`: Main game configuration (load at startup)
- `godmode.lua`: Special configuration for god mode (referenced in `drl.pas`)
- `src/drlconfig.pas`: Pascal-side configuration defaults
- `src/drlconfiguration.pas`: Configuration manager with all option definitions

**Core Logic:**
- `src/drlbase.pas`: Main game controller (TDRL class) - state machine, command processing
- `src/dfplayer.pas`: Player character class and progression
- `src/dfbeing.pas`: Creature/NPC base class, combat, movement, actions
- `src/dfitem.pas`: Item class, properties, effects
- `src/dflevel.pas`: Level/world container, spatial queries, physics
- `src/dfmap.pas`: Map structure (cells, walls, floors, fluids)
- `src/dfthing.pas`: Base entity class with Lua integration

**Testing:**
- Not detected - no test directory. Game tested via manual play.

**Scripting & Hooks:**
- `src/drlua.pas`: Lua system integration, Lua API bindings
- `src/drlhooks.pas`: Hook definitions (68 hook types for extensibility)
- `src/drlmodule.pas`: Module system, loading and validation
- `src/drlworkshop.pas`: Steam Workshop integration

**Input & Commands:**
- `src/drlcommand.pas`: Command object (represents player/NPC actions)
- `src/drlkeybindings.pas`: Keyboard input handling and configuration
- `src/drlio.pas`: Abstract IO layer (base class for text/graphics)
- `src/drlgfxio.pas`: Graphics rendering IO implementation (SDL3-based)
- `src/drltextio.pas`: Text/console IO implementation

**Views (UI Screens):**
- `src/drlplayerview.pas`: Inventory, equipment, character, traits screens
- `src/drlmainmenuview.pas`: Main menu
- `src/drlingamemenuview.pas`: Pause menu during gameplay
- `src/drlhelpview.pas`: Help/manual view
- `src/drlmoreview.pas`: "More" (item descriptions) popup
- `src/drlmodulechoiceview.pas`: Module selection screen
- `src/drlloadingview.pas`: Loading screen
- `src/drlrankupview.pas`: Level-up screen
- `src/drlassemblyview.pas`: Equipment assembly/modification
- `src/drlpagedview.pas`: Base class for multi-page views
- `src/drlconfirmview.pas`: Confirmation dialogs
- `src/drlchoiceview.pas`: Generic choice selection view
- `src/drlhudviews.pas`: Head-up display elements (minimap, messages)
- `src/drlmessagesview.pas`: Message log view

**HUD & Effects:**
- `src/drlstatistics.pas`: Player statistics tracking
- `src/drlminimap.pas`: Minimap rendering
- `src/drlmarkers.pas`: Cell/sprite markers (highlights, targeting)
- `src/drlmessagesview.pas`: Message buffer and display
- `src/drlanimation.pas`: Animation handling
- `src/drldecals.pas`: Visual effects (blood, explosions, etc.)

**Character & Items:**
- `src/drltraits.pas`: Player traits/perks system
- `src/drlperk.pas`: Individual perk implementation
- `src/drlinventory.pas`: Inventory management
- `src/drlmultimove.pas`: Multi-turn movement mode

**Data & Persistence:**
- `src/dfdata.pas`: Global game constants, exceptions, data structures
- `src/dfhof.pas`: Hall of Fame, high scores
- `src/drlwad.pas`: WAD file format reading

**Audio & Graphics:**
- `src/drlaudio.pas`: Sound and music system
- `src/drlspritemap.pas`: Sprite sheet management
- `src/drlgfxio.pas`: Graphics rendering

**Utilities:**
- `src/drlhelp.pas`: Help text management
- `src/drlmultimove.pas`: Multi-square movement input
- `src/drlbase.pas`: Targeting system (TTargeting class)

## Naming Conventions

**Files:**
- Core game data: `df*.pas` (DoomFire) prefix
  - Example: `dfplayer.pas`, `dfitem.pas`, `dfbeing.pas`
- UI/View files: `drl*.pas` (DRL) prefix
  - Example: `drlplayerview.pas`, `drlmainmenuview.pas`
- Utility files: `drl*.pas` as well
  - Example: `drlaudio.pas`, `drlconfig.pas`

**Classes:**
- Prefix indicates class type:
  - `T` prefix for all classes: `TPlayer`, `TLevel`, `TDRL`
  - Data classes: `TItem`, `TBeing`, `TPlayer`
  - View classes: `TPlayerView`, `TMainMenuView`
  - System classes: `TDRL`, `TDRLLua`, `TDRLModules`

**Unit Names:**
- Exact match to filename without .pas extension
- All lowercase with dash-style naming: `drlplayerview` unit in `drlplayerview.pas`

**Directories:**
- `bin/data/` structure mirrors module organization
- `bin/data/core/` is the base module (always loaded)
- `bin/modules/` contains additional content modules

## Where to Add New Code

**New Feature (Game Mechanic):**
- Primary code: `src/dfbeing.pas` or `src/dfplayer.pas` for player-specific
- Item mechanics: `src/dfitem.pas`
- Level/world: `src/dflevel.pas`
- Lua hooks: Add to `src/drlhooks.pas` definitions, then implement in `bin/data/core/*.lua`

**New UI Screen/View:**
- Implementation: Create `src/drlnewview.pas` following pattern from `src/drlplayerview.pas`
- Base class: `TIOLayer` (from Valkyrie)
- Integration: Add to view dispatch in `src/drlbase.pas` or relevant menu
- Call pattern: `TDRL.IO.WaitForLayer()` for modal views

**New Command Type:**
- Command definition: `src/drlcommand.pas` - add static creator method
- Handler: Add case in `TDRL.HandleCommand()` in `src/drlbase.pas`
- Dispatch: Call from appropriate view or action handler

**Traits/Perks System:**
- Definition: `bin/data/core/blueprints.lua` - add to traits table
- Implementation: `src/drltraits.pas` or `src/drlperk.pas`
- Hooks: `src/drlhooks.pas` - define hook points, Lua scripts implement behavior

**Lua Script Integration:**
- Game mechanics: `bin/data/core/` (core module, always present)
- Module-specific: `bin/modules/[modulename]/data/`
- Pattern: Use existing Lua hook system, call via `TThing.CallHook()`

**Audio/Graphics:**
- Sound IDs: Define in Lua, load via `drlaudio.pas`
- Sprites: Define in Lua, load via `drlspritemap.pas`
- Assets: Package in WAD files via `makewad.pas`

## Special Directories

**bin/data/core/ (Core Game Scripts):**
- Purpose: Lua code for core game mechanics
- Generated: No (hand-written Lua)
- Committed: Yes
- Key structure:
  - `meta.lua`: Module metadata
  - `main.lua`: Initialization and main hooks (OnLoad, OnLoaded, etc.)
  - `blueprints.lua`: Item/Being/Challenge definitions
  - `generator.lua`: Dungeon generation algorithms
  - `being.lua`: Enemy definitions and behaviors
  - `item.lua`: Item mechanics
  - `level.lua`: Level generation parameters
  - `player.lua`: Player class/trait definitions
  - `aitk.lua`: AI decision making
  - `mortem.lua`: Death screen formatting

**bin/data/drl/ (Main Module Data):**
- Purpose: Assets and Lua for main game module
- Contents: Organized by type (help/, fonts/, graphics/, levels/, ascii/, items/)
- Generated: Lua compiled into WAD file by `makewad.pas`
- Committed: Asset sources committed, compiled .wad deployed

**bin/modules/ (Modular Content):**
- Purpose: Optional game variants (classic, challenges, expansions)
- Structure: Each module is a .module folder with meta.lua and data/
- Example: `classic.module/meta.lua` declares module properties
- Steam Workshop: Modules can be published/subscribed via Steam

**old/ (Legacy Code):**
- Purpose: Deprecated/historical code kept for reference
- Contents: Older implementations of features
- Not compiled: Old directory excluded from build

**ext/windows/ (Platform-Specific):**
- Purpose: Windows-only tools (console wrappers, DLLs)
- Generated: Some compiled, some source
- Committed: Varies by content

---

*Structure analysis: 2026-02-08*

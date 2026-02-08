# Architecture

**Analysis Date:** 2026-02-08

## Pattern Overview

**Overall:** Layered architecture with state machine pattern for game loop, modular Lua script system for extensibility.

**Key Characteristics:**
- Game state machine driving turn-based action flow
- Entity-based game world (Level contains Things, Beings, Items)
- Lua hook system for extensibility across game events
- Separated rendering layers (graphics vs. text console)
- Module system for core game content and user mods (via WAD files)

## Layers

**Presentation/View Layer:**
- Purpose: Render game state and handle user interaction
- Location: `src/drlio.pas`, `src/drlgfxio.pas`, `src/drltextio.pas`, view files (`drlplayerview.pas`, `drlmainmenuview.pas`, etc.)
- Contains: IO abstraction, view classes, UI elements, animation handlers
- Depends on: Game state, Player, Level data
- Used by: Main game loop in `drlbase.pas`

**Game Logic Layer:**
- Purpose: Core game mechanics, turn processing, action validation
- Location: `src/drlbase.pas`, `src/dfplayer.pas`, `src/dfbeing.pas`, `src/dfitem.pas`
- Contains: TDRL main controller, action handling, command processing, combat mechanics
- Depends on: Level, entities (Beings, Items), Lua hooks
- Used by: Main program (`drl.pas`), command handlers

**World/Level Layer:**
- Purpose: Manage level state, spatial queries, entity placement, physics
- Location: `src/dflevel.pas`, `src/dfmap.pas`
- Contains: TLevel (map, vision, fluids), spatial containers, pathfinding
- Depends on: Things (Beings, Items), cell properties, Lua hooks
- Used by: Game logic, pathfinding, visibility calculations

**Entity/Data Layer:**
- Purpose: Represent game objects and their properties
- Location: `src/dfthing.pas`, `src/dfbeing.pas`, `src/dfitem.pas`, `src/dfplayer.pas`
- Contains: TThing (base), TBeing (creatures), TItem (objects), TPlayer (player character)
- Depends on: Lua entity system, traits, perks, equipment slots
- Used by: Level, game logic, combat calculations

**Configuration & Scripting Layer:**
- Purpose: Load game configuration, Lua scripts, module metadata
- Location: `src/drlconfiguration.pas`, `src/drlua.pas`, `src/drlconfig.pas`
- Contains: Configuration manager, Lua system initialization, script loading
- Depends on: File I/O, Lua interpreter
- Used by: Initialization, all game systems

**Module System Layer:**
- Purpose: Load and manage modular game content
- Location: `src/drlmodule.pas`, `src/drlworkshop.pas`
- Contains: TDRLModules (discovery and activation), module metadata, WAD file handling
- Depends on: File system, Lua, configuration
- Used by: Initialization, core game systems

## Data Flow

**Initialization Sequence:**

1. `drl.pas` program starts → creates `TDRLConfiguration`
2. Parses command-line arguments (god mode, config path, etc.)
3. `drlbase.pas` `TDRL.Initialize()` called
   - Loads modules via `drlmodule.pas`
   - Creates Lua system (`drlua.pas`)
   - Initializes IO layer (`drlio.pas`)
   - Loads data via `dfdata.pas`
4. Enters menu state and waits for player input

**Game Loop (Main Action Processing):**

1. `TDRL.Run()` executes main game loop
2. Current state (DSMenu, DSPlaying, etc.) determines behavior
3. Player input captured via IO layer (`drlio.pas`)
4. Command created and passed to `TDRL.HandleCommand()`
5. Commands dispatch to specific handlers:
   - `HandleMoveCommand()` → move validation → `TBeing.Action()`
   - `HandleFireCommand()` → targeting, missile creation → `TBeing.Attack()`
   - `HandleActionCommand()` → context-dependent actions
6. Being/Item action executes:
   - Lua hooks called (`CallHook()`) at key points
   - Level physics applied (collision, damage, etc.)
   - Animations queued in IO layer
7. Level ticks after each action (fluids, regeneration, AI)
8. View updated to reflect new game state
9. Loop continues until game state changes or quit

**Save/Load Flow:**

1. `TDRL.WriteSaveFile()` called before level transition or on crash
2. Player serialized via `dfplayer.pas` streaming
3. Level data serialized
4. Module state saved
5. On load: `TDRL.LoadSaveFile()` reverses process, restores game state

**State Management:**

- Global `DRL: TDRL` instance holds game state
- Global `Player: TPlayer` reference to active player
- Global `Lua: TDRLLua` Lua system instance
- Global `Configuration: TDRLConfiguration` settings
- `TDRLState` enum tracks game states: DSStart, DSMenu, DSLoading, DSPlaying, DSSaving, DSNextLevel, DSQuit, DSFinished

## Key Abstractions

**TDRL (Game Controller):**
- Purpose: Central orchestrator for all game logic
- Examples: `src/drlbase.pas`
- Pattern: Singleton, state machine, command dispatcher

**TLevel (World Container):**
- Purpose: Spatial container for game world
- Examples: `src/dflevel.pas`
- Pattern: Hierarchical node system (TLuaMapNode), spatial grid for entities
- Key methods: `Add()`, `Remove()`, `isPassable()`, `CallHook()`, `playSound()`

**TThing/TBeing/TItem (Entity Hierarchy):**
- Purpose: Represent game objects with properties and behavior
- Examples: `src/dfthing.pas`, `src/dfbeing.pas`, `src/dfitem.pas`
- Pattern: Inheritance, Lua-scriptable via `TLuaEntityNode`
- Properties exposed to Lua for modification (HP, Armor, equipment, etc.)

**TCommand (Action Representation):**
- Purpose: Encapsulate player/being actions as objects
- Examples: `src/drlcommand.pas`
- Pattern: Simple struct with builder-style static creators
- Fields: Command type, target coordinate, item, slot, flags

**Hook System (Lua Event Dispatch):**
- Purpose: Enable Lua scripts to respond to game events
- Examples: `src/drlhooks.pas` (68 hook types)
- Pattern: Flag-based dispatch, variadic parameters, chained hooks through levels/modules
- Hook execution: `TThing.CallHook()` → Lua system → user scripts

**TDRLModules (Content Management):**
- Purpose: Discover, validate, and activate game modules
- Examples: `src/drlmodule.pas`
- Pattern: Factory pattern with metadata discovery
- Source types: WAD files, source folders, Steam Workshop

## Entry Points

**Program Entry:**
- Location: `src/drl.pas`
- Triggers: User launches drl.exe
- Responsibilities: Parse arguments, create Configuration, initialize TDRL, run main loop

**Main Game Loop:**
- Location: `src/drlbase.pas` - `TDRL.Run()`
- Triggers: After menu selection (game started)
- Responsibilities: State machine loop, input handling, view updates

**Level Entry:**
- Location: `src/drlbase.pas` - `TDRL.Load()` or level transition
- Triggers: Starting new game or moving between levels
- Responsibilities: Load/generate level, place player, initialize enemies

**View Update:**
- Location: `src/drlio.pas` - `Update()` override in subclasses
- Triggers: Every frame
- Responsibilities: Render game state, process input from UI layer, update animations

## Error Handling

**Strategy:** Exception-based with try/catch wrapping in main loop

**Patterns:**
- Custom exception types: `EZlibError`, `EDunGenException`, `EItemException`
- Crash mode: `TDRL.FCrashSave` flag, auto-saves on exception
- `EXCEPTEMMITED` flag prevents multiple error dialogs
- Lua errors wrapped in `LuaSystem.ProtectedRun()` calls
- Try/catch in `drl.pas` main block with crash file generation

## Cross-Cutting Concerns

**Logging:**
- Via `vlog.pas` (external, Valkyrie library)
- Two sinks: file and console
- Severity levels: LOGDEBUG, LOGINFO, LOGWARNING, LOGERROR
- `DEBUG` flag enables extra logging in conditional code

**Validation:**
- Blueprint system (`dfdata.pas`) provides type/range checking for game objects
- `TMenuResult` validates player choices (class, difficulty, traits)
- Item/Being creation validates against blueprints
- `TDRL.Validate()` for modules

**Authentication/Authorization:**
- God mode: `GodMode` flag disables progression/death
- Challenge modes: Selected at game start, modify rules via Lua hooks
- Difficulty levels: Control enemy scaling and loot

**Messaging:**
- Player messages via `TDRL.IO.Msg()` (goes to message buffer)
- Messages prefixed with status tags (success/fail/neutral)
- Mortem data collected in `MortemData` array for post-game report
- Memorial written via `dfplayer.pas` after death

---

*Architecture analysis: 2026-02-08*

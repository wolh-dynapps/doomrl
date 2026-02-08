# Coding Conventions

**Analysis Date:** 2026-02-08

## Naming Patterns

**Files:**
- Unit files (modules): lowercase with prefix denoting category
  - Example: `drlio.pas` (drl + io)
  - Example: `dfdata.pas` (df + data)
  - Example: `dfbeing.pas` (df + being)
  - Pattern: Descriptive lowercase names, ~2-3 character prefix + descriptor
- Class files: Single unit per main class, prefixed with category
- Test files: Located in `/old/` directory (legacy, not active)

**Classes:**
- Pascal class convention: CamelCase with prefix indicating type
  - Example: `TBeing`, `TItem`, `TLevel`, `TDRLConfig`, `TTraits`
  - Prefix `T` denotes Type definition
  - Major data classes: `TLevel`, `TBeing`, `TItem`, `TThing`
  - Record types: Uppercase with `T` prefix, e.g., `TMenuResult`, `THOFRank`

**Functions/Procedures:**
- Pascal convention: CamelCase starting with uppercase letter
  - Example: `CanPick()`, `Upgrade()`, `CallHook()`, `GetBonus()`
  - Action methods: `Create()`, `Destroy()`, `Initialize()`
  - Query methods: `Get*()`, `Is*()`, `Can*()` patterns
  - Example: `GetName()`, `IsPlayer()`, `CanDualWield()`
  - Callback/Hook names: `On*()` pattern
  - Example: `OnCreate()`, `OnDie()`, `OnAction()`

**Constants:**
- Uppercase with underscores for multi-word constants
  - Example: `MAXTRAITS`, `PlayerSafeZone`, `CoreModuleID`
  - Compiler directives: All caps with underscores
  - Example: `TIG_EV_NONE`, `Hook_OnCreate`, `CF_DOORHACK`
  - Configuration paths: Descriptive, lowercase with underscores
  - Example: `ConfigurationPath`, `SettingsPath`, `ModuleUserPath`

**Variables:**
- Pascal convention: Prefix indicating scope/type
  - Local variables: `i`, `iValue`, `iOther`, `iTable` (i prefix for local/intermediate)
  - Class members: `F` prefix for private fields
  - Example: `FHP`, `FPerks`, `FValues[]`, `FMax`, `FBlocked[]`
  - Global/module vars: No prefix, camelCase
  - Example: `ThisSeed`, `GameRealTime`, `Config`

**Types/Generics:**
- Specialized generic types: Descriptive names with generics syntax
  - Example: `TIntHashMap = specialize TGHashMap<Integer>`
  - Example: `TStringGArray = specialize TGArray<AnsiString>`
  - Example: `TASCIIImageMap = specialize TGObjectHashMap<TUIStringArray>`

## Code Style

**Formatting:**
- No explicit formatter configured (no .editorconfig or .prettierrc found)
- Standard Pascal indentation: 2-space indentation observed
- Code blocks use standard Pascal begin/end pairs
- Interface/implementation sections clearly separated

**Linting:**
- No linting tool configured (no .eslintrc or similar)
- Code uses FreePascal compiler directives extensively
  - Example: `{$INCLUDE drl.inc}` at top of every unit
  - Conditional compilation: `{$IFDEF WINDOWS}`, `{$IFNDEF}`
  - Optimization directives: `{$OPTIMIZATION ON|OFF}` for platform-specific optimization
  - Compiler settings: `{$MODE OBJFPC}`, `{$INTERFACES CORBA}`, `{$COPERATORS ON}`, `{$INLINE ON}`

**Compilation Settings (drl.inc):**
- MODE: OBJFPC (Object-Oriented FreePascal)
- Interfaces: CORBA style
- C-style operators enabled
- Inline functions enabled
- Platform-specific optimization settings in `drl.inc`

## Import Organization

**Order (uses clause):**
1. System units (Classes, SysUtils, etc.)
2. External library units (vio, vrltools, vluaconfig, etc. from FPCValkyrie)
3. Game-specific data units (dfdata, dfthing, dfbeing, etc.)
4. Game-specific feature units (drlspritemap, drlaudio, drlkeybindings, etc.)

**Example from `drlio.pas`:**
```pascal
uses {$IFDEF WINDOWS}Windows,{$ENDIF} Classes, SysUtils,
     vio, vrltools, vluaconfig, vglquadrenderer, vmessages, vtextures, vtigstyle,
     vuitypes, vluastate,  viotypes, vioevent, vioconsole, vuielement, vgenerics, vutil,
     dfdata, dfthing, dfbeing, drlspritemap, drlaudio, drlkeybindings, drlloadingview;
```

**Path Aliases:**
- Not explicitly used in Pascal; relative imports only
- Units resolved based on FreePascal project structure (drl.lpi and drlwad.lpi define search paths)

## Error Handling

**Exception Patterns:**
- Custom exception classes inherit from `EException` or `EStreamError`
  - Example: `EZlibError = class(EStreamError)`
  - Example: `EDunGenException = class(EException)`
  - Example: `EItemException = class(EException)`
- Try/finally blocks used for resource cleanup
  - Example from `drltraits.pas`: `with LuaSystem.GetTable([...]) do try ... finally Free; end;`
- Silent failures with Exit/Return instead of exceptions
  - Example: `if FBlocked[aTrait] then Exit(False);`
  - Pattern used extensively for validation and early returns

**Hook System (instead of traditional error handling):**
- Centralized hook pattern: `CallHook()` and `CallHookCheck()` methods
- Hooks defined in `drlhooks.pas` with numbered constants (Hook_OnCreate, Hook_OnDie, etc.)
- Example: `LuaSystem.ProtectedCall(['traits',aTrait,'OnPick'], [Player, FValues[aTrait]])`
- Chained hooks propagate up through Level → Module → Challenge → Core

## Logging

**Framework:** console or custom game messaging system (not standard logging library)

**Patterns:**
- Game messages via `DRL.IO.Msg()` for player-facing text
  - Example: `IO.Msg('Player took damage');`
- Sound playback for feedback: `PlaySound()`
  - Example: `PlaySound('impact', aCoord)`
- Screen effects for visual feedback: `Blink()`, `addScreenShakeAnimation()`
  - Example: `addScreenShakeAnimation(500, 0, 2.5, Direction)`
- Debug output likely via compiler directive `{.$DEFINE DEBUG}` when enabled

## Comments

**When to Comment:**
- Filename and copyright header at top of every unit (required)
  - Format: Unit name, description, copyright year range
  - Example: `DFBEING.PAS -- Creature control and data in DRL`
- Hook definitions documented with applicable scopes
  - Example: `Hook_OnCreate = 0; // Being and Item -> Level, Module, Challenge, Core (Chained)`
- Complex game mechanics: movement cost calculation, damage calculation, field of view
- TODO/FIXME comments for technical debt (18 found in codebase)

**Comment Count:**
- Sparse comments in implementation sections (working code is self-documenting via naming)
- TODO items noted in code:
  - `/src/dfbeing.pas:1634` - "Change to Player.RegisterKill(kill)"
  - `/src/drlanimation.pas:583-588` - "remove hack!" (2 instances)
  - `/src/drlbase.pas:1586` - "cleanup and remove"
  - `/src/drlhooks.pas:59` - "merge with above"

**Documentation Style:**
- No JSDoc/TSDoc used (Pascal convention is XML comments via {/// comment})
- Interface sections document public API via parameter and return descriptions inline
- Example from `dfitem.pas`:
  ```pascal
  function GetProtection : Byte;
  function GetResistance( const aResistance : AnsiString ) : Integer;
  function Description( aSingle : Boolean ) : Ansistring; overload;
  ```

## Function Design

**Size:** Functions range from 5-50 lines for most gameplay code
- Small query functions: `IsPlayer()`, `canDualWield()`, `Dead()` (1-3 lines)
- Medium action functions: `TryMove()`, `Attack()`, `Reload()` (20-40 lines)
- Large behavior functions: `CallHook()`, game loop handlers (50+ lines)

**Parameters:**
- Explicit type declarations: all parameters have AnsiString, Boolean, Byte, Integer, or custom types
- Optional parameters with defaults:
  - Example: `aDelay : DWord = 0`
  - Example: `aSecond : Boolean = False`
  - Example: `aVisualMultiplier : Single = 1.0`
- Array parameters: `const aParams : array of Const` pattern for variable arguments
- Overloading used extensively for convenience variants
  - Example: `PlaySound(soundID)`, `PlaySound(soundID, position)`, `PlaySound(soundID, position, delay)`

**Return Values:**
- Boolean: True = success/exists, False = failure/doesn't exist
- Typed returns: Specific types like `TMoveResult`, `Integer`, `AnsiString`
- Exit() used for immediate return with value (Pascal convention)
- Early returns for validation: `if condition then Exit(False);`

## Module Design

**Exports:**
- Clear interface/implementation separation (standard Pascal practice)
- Public members declared in type definition under `public` section
- Protected members for internal class use (not inherited)
- Published members for properties visible to Lua/runtime inspection
  - Example from `dfitem.pas`: `published property Max : Integer read FMax;`

**Barrel Files:**
- Not used; each unit is single-responsibility
- Example files represent unified concerns:
  - `drlio.pas` - All I/O operations
  - `dfbeing.pas` - All creature/NPC logic
  - `dfitem.pas` - All item logic
  - `dflevel.pas` - All level/dungeon logic

**Lua Integration:**
- All major classes expose `RegisterLuaAPI()` class method
  - Example: `class procedure RegisterLuaAPI();`
- Lua data loading via `LuaLoad(Table : TLuaTable)` protected method
  - Example from `dfthing.pas`: reads 'ascii', 'color', 'sound_id', 'name', 'hp', 'armor', 'color_id'
- Hooks called via `LuaSystem.ProtectedCall()` with parameter arrays

---

*Convention analysis: 2026-02-08*

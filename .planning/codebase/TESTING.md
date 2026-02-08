# Testing Patterns

**Analysis Date:** 2026-02-08

## Test Framework

**Runner:**
- No active test framework detected (FreePascal/Delphi native testing)
- Legacy test files found in `/old/` directory:
  - `/old/costest.lpi` - Old Lazarus project file
  - `/old/costest.lpr` - Old test program file
- Current codebase contains no unit test suites

**Assertion Library:**
- Not detected - legacy tests appear to be manual/functional testing only

**Run Commands:**
- Build via Lazarus: `Build drl.exe (debug)` task in VS Code
- Build via Lua: `lua5.1 makefile.lua` at project root
- No dedicated test execution commands

## Test File Organization

**Location:**
- Test files segregated in `/old/` directory (archived/legacy)
- Active codebase in `/src/` has no co-located test files
- No `*.test.pas` or `*.spec.pas` naming convention observed

**Naming:**
- Legacy: `costest.lpr` (test program file, Pascal program format)
- Pattern not actively used in current codebase

**Structure:**
```
/doomrl
├── /src             # Main source code (no tests)
│   ├── drlio.pas
│   ├── dfdata.pas
│   ├── dfbeing.pas
│   └── ... (24,895 lines total, all source)
└── /old             # Archived/legacy code (includes test files)
    ├── costest.lpi  # Lazarus project
    └── costest.lpr  # Program
```

## Test Structure

**Test Philosophy:**
- No unit test framework integration detected
- Testing appears to be functional/integration testing during play
- Lua hooks system provides extensibility for custom validation

**Hook System (closest to test instrumentation):**
- 68+ hooks defined in `drlhooks.pas` for event observation
  - Hooks allow mods/plugins to observe and react to game events
  - Hook constants: `Hook_OnCreate`, `Hook_OnDie`, `Hook_OnAction`, `Hook_OnDamage`, etc.
  - Example from `drlhooks.pas` lines 11-85

**Patterns:**
- Setup: Lua configuration files (`config.lua`, `settings.lua`) initialize game state
- Runtime validation: Hooks trigger during gameplay to validate state
- Teardown: Custom hook `Hook_OnUnLoad` (Line 48: `Hook_OnUnLoad = 36`) triggers cleanup

**Example Hook Pattern (from `drlhooks.pas`):**
```pascal
const
  Hook_OnCreate        = 0;   // Being and Item -> Level, Module, Challenge, Core (Chained)
  Hook_OnDie           = 4;   // Trait, Being, Level, Module, Challenge, Core (Chained)
  Hook_OnAction        = 1;   // Being
  Hook_OnAttacked      = 2;   // Trait, Being
  Hook_OnDamage        = 48;  // Trait, Being, Item
  Hook_OnReceiveDamage = 49;  // Trait, Being
```

## Mocking

**Framework:** Not detected - no mocking library

**Patterns:**
- No mock objects or test doubles found
- Lua-based validation: `LuaSystem.Defined()` checks if hooks exist
  - Example from `drltraits.pas:53`: `if not LuaSystem.Defined(['traits',aTrait,'OnPick']) then Exit(False);`
- Dynamic Lua table interaction provides duck-typing for testing custom behavior

**What to Mock:**
- Not applicable without test framework

**What NOT to Mock:**
- Lua integration points: Hooks and data loading must use real Lua system for correctness

## Fixtures and Factories

**Test Data:**
- No dedicated fixture files found
- Game data loaded via Lua tables from WAD files (compiled binary archives)
- Configuration via:
  - `/src/drlconfig.pas`: Centralized configuration loading
  - Example: `ConfigurationPath : AnsiString = 'config.lua';`

**Location:**
- Config: Loaded from `config.lua` (path defined in `dfdata.pas`)
- Game rules/traits: Loaded from WAD files via `vluasystem`
- Player data: Loaded from save files via `CreateFromStream()` pattern

**Example Data Loading (from `dfthing.pas:66-86`):**
```pascal
procedure LuaLoad( Table : TLuaTable );
begin
  FAnimCount   := 0;
  FPerks       := nil;
  FGylph.ASCII := Table.getChar('ascii');
  FGylph.Color := Table.getInteger('color');
  FSoundID     := Table.getString('sound_id','');
  Name         := Table.getString('name');
  FHP          := Table.getInteger('hp',0);
  FArmor       := Table.getInteger('armor',0);
  // ... ReadSprite(Table, FSprite);
end;
```

## Coverage

**Requirements:** Not enforced - no coverage tool detected

**View Coverage:**
- Not applicable without test framework

## Test Types

**Unit Tests:**
- Not implemented in active codebase
- Legacy: Archived test files in `/old/` directory

**Integration Tests:**
- Functional testing via gameplay
- Lua hooks validate game state during play
- Example: `Hook_OnDamage` triggers custom damage calculation in traits/items

**E2E Tests:**
- None detected
- Manual testing through gameplay appears to be primary testing method

## Common Patterns

**Async Testing:**
- Not applicable; FreePascal is synchronous

**Error Testing:**
- Try/Finally pattern used for cleanup (not error assertions)
  - Example from `drltraits.pas:55-71`:
    ```pascal
    with LuaSystem.GetTable(['klasses',aKlass,'trait',aTrait]) do
    try
      if (aCharLevel < 12) and (Self.FValues[ aTrait ] >= getInteger( 'max', 1 )) then Exit( False );
      iReqLevel := getInteger( 'reqlevel', 0 );
      if iReqLevel > 0 then iReqLevel += Self.FValues[ aTrait ] * 3;
      if aCharLevel < iReqLevel then Exit( False );
    finally
      Free;
    end;
    ```

**State Validation:**
- Boolean query methods validate state
  - `CanPick()`: validates trait pickup conditions
  - `isPassable()`: validates tile walkability
  - `ItemVisible()`: validates item visibility to player
  - Example: `BeingVisible(coord, aBeing)` checks if being is visible

**Resource Cleanup:**
- `CreateFromStream()` / `WriteToStream()` pattern for save/load
  - All major classes implement serialization: `TBeing`, `TItem`, `TLevel`, `TTraits`
  - Destructor cleanup: `destructor Destroy; override;`

## Testing Strategy (Implicit)

**Hook-Based Validation:**
The project uses a hook system to allow mods and game features to observe and validate state:
- Hooks fire at key game events (creation, death, damage, action, etc.)
- Custom hooks can implement validation logic in Lua
- Example: `Hook_OnReceiveDamage` allows traits to calculate actual damage received

**Lua Extensibility as Testing:**
- Lua integration allows runtime modification of game logic
- Custom challenge modes and traits validate game mechanics
- Configuration files provide test data without code recompilation

**Manual Gameplay Testing:**
- Primary testing method appears to be playthrough validation
- Regression testing via recent commits: "fix for Ancient crash", "fix agility mod crash"
- Sound validation via `PlaySound()` calls can be used to identify code paths

---

*Testing analysis: 2026-02-08*

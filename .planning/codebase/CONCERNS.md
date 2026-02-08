# Codebase Concerns

**Analysis Date:** 2026-02-08

## Tech Debt

**Level data storage dependency:**
- Issue: `level.data` metatables depend on player having a properly registered property, but no validation occurs. Silent failures if player property doesn't exist yet.
- Files: `bin/data/core/level.lua:422-440`
- Impact: Level-specific data (temporary state) may fail to store/retrieve without error, causing data loss during gameplay
- Fix approach: Add explicit property existence checks in `__newindex` and `__index` metamethods. Fail loudly with diagnostic error if player.level_data not initialized.

**Incomplete name generation:**
- Issue: Random name generation has hardcoded TODO comment indicating incomplete list of names
- Files: `bin/data/drl/main.lua:710`
- Impact: Player name variety limited; name generator not reaching intended scope
- Fix approach: Expand names table with additional entries. Consider data-driven approach (separate names.lua file) to make maintenance easier.

**OS-specific message stubs:**
- Issue: Quit messages have TODO for OS-specific variants (Windows, Linux, macOS) but all platforms use same generic messages
- Files: `bin/data/drl/main.lua:786`
- Impact: Platform-specific humor/context missing; reduces personalization across platforms
- Fix approach: Create conditional branches based on `OS` global or environment detection. Create platform-specific message tables.

**Unresolved naming conflicts:**
- Issue: Several items/features have unresolved naming discussions marked with XXX comments
- Files: `bin/data/drl/items/uitems.lua:239` (article handling for "Subtle Knife"), `bin/data/drl/main.lua:780` (missing character names)
- Impact: Design decisions deferred; code contains workarounds instead of solutions
- Fix approach: Make final naming decisions and document rationale. Remove commented alternatives.

**Ambiguous game mechanics:**
- Issue: Berserk pack perk behavior in Chain Court marked with XXX - uncertain whether it should apply on first pickup always or only in specific level
- Files: `bin/data/drl/items/eitems.lua:73`
- Impact: Player behavior differs from intended design in specific levels
- Fix approach: Define intended behavior in design doc and add conditional logic with clear comment explaining mechanics.

## Known Bugs

**Recent crash fixes:**
- Ancient creature crash in level generation - Fixed in commit `06bee24`
  - Files: `src/dflevel.pas` (15 lines added)
  - Trigger: Unknown exact reproduction steps
  - Status: Patched but root cause not documented

- Assembly view crash with missing request_desc - Fixed in commit `653d3b7`
  - Files: `src/drlassemblyview.pas:90`
  - Trigger: Mod arrays without request_desc field cause crash
  - Status: Patched with empty string default
  - Risk: Other Lua fields may have same issue; defensive defaults now pattern to follow

- Agility modifier crash - Fixed in commit `0ae000d`
  - Root cause not visible in commit messages
  - Status: Patched but pattern suggests ongoing stability issues

**AI infinite loop protection:**
- Issue: AI state machine has safety counter limit (1000 iterations) but error message is non-descriptive
- Files: `bin/data/core/aitk.lua:18-21`
- Impact: If AI enters infinite loop, game throws error but doesn't log which being/state caused it
- Fix approach: Add being ID and state name to error message for debugging: `error("AI infinite loop: being "..self.id.." in state "..old_state)`

**Graveyard visualization bug:**
- Issue: Graveyard drawing in mortem screen has hardcoded bounds that don't match display logic
- Files: `bin/data/core/mortem.lua:119` - line calculates identical bounds twice: `math.min(20, math.max(1,player.x-30))` used for both vx range start and end calculation
- Impact: Graveyard display shows incorrect portion of the final level
- Trigger: View death graveyard on any completed level
- Fix approach: Fix second bound calculation to use `+MAXX-20` properly

**Pathfinding logging without context:**
- Issue: Debug log "path fail" in AI pathfinding has no context about which being or target
- Files: `bin/data/core/aitk.lua:142` (referenced as `core.log('path fail')`)
- Impact: Impossible to debug failed pathfinding in live game
- Fix approach: Add being and target coordinates to log message

## Security Considerations

**Crash save exploitation:**
- Risk: Game auto-saves on crash at nightmare difficulty with condition `(FDifficulty < DIFF_NIGHTMARE)`, potentially allowing intentional crashes to revert dangerous situations
- Files: `src/drlbase.pas:1432`
- Current mitigation: Nightmare difficulty (hardest setting) blocks crash saves, but lower difficulties allow unlimited resets via crashes
- Recommendations: Track consecutive crashes and increase difficulty penalty after N crashes. Log crash frequency in statistics for detection.

**Lua error handling in hooks:**
- Risk: Hook system catches exceptions but error context is minimal - `CallHookCheck` and `ProtectedCall` mask Lua errors
- Files: `src/drlua.pas` (hook registration and execution)
- Current mitigation: Try/except blocks in Pascal catch exceptions
- Recommendations: Log full Lua stack traces on hook errors. Create detailed error context including which hook, which object, what parameters.

**Unvalidated Lua content loading:**
- Risk: WAD files are decrypted and Lua content executed without sandboxing
- Files: `src/drlua.pas`, `src/makewad.pas`
- Current mitigation: None visible - Lua runs with full access to Pascal API
- Recommendations: Evaluate if module sandboxing is needed. Document trust model for custom modules.

## Performance Bottlenecks

**AI patrol area caching without expiration:**
- Problem: Once computed, `patrol_area` is never recalculated even if level changes
- Files: `bin/data/core/aitk.lua:24-33`
- Cause: Cache only checks `if not self.patrol_area then` - permanent once set
- Improvement path: Add level change hook to clear patrol_area cache. Or add TTL-based expiration to patrol_area.

**Nested table lookups in being properties:**
- Problem: Many being operations iterate inventory or equipment multiple times per action
- Files: `bin/data/core/being.lua:34-57` (seek_ammo), `bin/data/core/being.lua:49-56` (has check)
- Cause: No caching of item searches; O(n) per query
- Improvement path: Cache item lookups by slot/type. Invalidate cache only on inv changes.

**Difficulty-based danger level recalculation:**
- Problem: Danger level calculated inline in `level:get_being_table()` with clamp operation every call
- Files: `bin/data/core/level.lua:20-21`
- Cause: `dmod = dmod or math.clamp((DIFFICULTY-2)*3, 0, 6)` recalculated if dmod not passed
- Improvement path: Cache difficulty modifier at level start. Only recalculate on difficulty change.

**Full scope being/item table generation:**
- Problem: `get_being_table` and `get_item_table` iterate ALL beings/items every generation, filtering by level
- Files: `bin/data/core/level.lua:19-45`, `bin/data/core/level.lua:48-75`
- Cause: No indexed lookup tables by level range
- Improvement path: Pre-compute level-indexed tables at game load. Separate beings/items into level-appropriate buckets.

## Fragile Areas

**Hook system priority chain:**
- Files: `src/drlhooks.pas`, `bin/data/core/level.lua`
- Why fragile: 68+ hooks with undefined priority. Breaking one hook breaks entire chain. No hook validation at registration time.
- Safe modification: Add hook validation function that tests all registered hooks exist and return expected types. Document hook ordering explicitly.
- Test coverage: No automated hook testing visible. Manual testing only.

**State machine in TDRL:**
- Files: `src/drlbase.pas:1300-1440`
- Why fragile: Complex nested state machine (`DSStart`→`DSMenu`→`DSLoading`→`DSPlaying`→`DSQuit`) with try/except wrapping entire cycle. Single exception during state transition can cascade.
- Safe modification: Create explicit state transition validators. Log state transitions with timestamps.
- Test coverage: No visible test harness for state machine. Gameplay testing only.

**Level generation with bsp trees:**
- Files: `bin/data/core/bsp.lua` (referenced in generators), `bin/data/drl/generator.lua:491`, `bin/data/drl/generators.lua`
- Why fragile: Complex recursive BSP generation with flood_tile operations. Failures noted but not handled.
- Safe modification: Add extensive validation after generation. Check for invalid level states (unreachable areas, missing stairs).
- Test coverage: No generation testing visible. Live game generates levels as only test.

**Lua↔Pascal entity lifecycle:**
- Files: `src/drlua.pas`, `bin/data/core/being.lua:15` (checks `if not self.__ptr then return end`)
- Why fragile: Lua objects maintain pointers to Pascal objects via `__ptr`. Deletion or garbage collection can invalidate pointers silently.
- Safe modification: Implement explicit entity lifecycle tracking. Wrap all __ptr dereferences in validation checks. Add hook when Pascal object destroyed.
- Test coverage: No lifecycle tests. Manual gameplay testing reveals issues only when they crash.

## Scaling Limits

**Creature population cap:**
- Current capacity: No visible hard cap on creatures, but AI has safety counter (1000 iterations)
- Limit: Beyond ~200 creatures on visible map, AI performance degrades exponentially
- Scaling path: Implement creature pooling/LOD system. Reduce AI update frequency for distant creatures. Use spatial partitioning for pathfinding.

**Item inventory per being:**
- Current capacity: Inventory stored as linked list in Pascal (TThing.FChild)
- Limit: Unknown but likely O(n) lookup time; becomes noticeable with 50+ items
- Scaling path: Implement slot-based quick access. Cache item lookups by ID. Move to hash table for large inventories.

**Level size and generation:**
- Current capacity: Fixed MAXX=80, MAXY=25 grid
- Limit: Level generation time grows quadratically with size
- Scaling path: Implement chunked level generation. Cache generated chunks. Use lazy generation for off-screen areas.

## Dependencies at Risk

**Lua 5.1 hard requirement:**
- Risk: Code explicitly depends on Lua 5.1 (not 5.2+, not 5.3+). DRL references DLL by name and uses 5.1-specific env-table features.
- Files: `src/drlua.pas` (Lua library loading), `CLAUDE.md` (documented constraint)
- Impact: Cannot upgrade Lua without significant refactoring. Lua 5.1 has known vulnerabilities unfixed since 2006.
- Migration plan: Plan migration to Lua 5.4 (latest stable). Replace env-table usage with proper upvalues. Test all 70 Lua files for compatibility.

**fpcvalkyrie sibling dependency:**
- Risk: Engine expects `../fpcvalkyrie/` sibling directory with specific branch alignment
- Files: `CLAUDE.md`, build system references
- Impact: Build breaks if valkyrie moved or branch diverges. No version pinning.
- Migration plan: Document exact commit hash or tag for fpcvalkyrie dependency. Create submodule or vendoring system.

**FreePascal compiler version unspecified:**
- Risk: Code uses `{$MODE OBJFPC}` and directives but no minimum FPC version specified
- Files: `src/drl.inc`, all `.pas` files
- Impact: Unknown if code compiles on current FPC versions. May use obsolete syntax.
- Migration plan: Specify minimum FPC version (e.g., 3.2.2). Test builds against multiple FPC versions in CI.

## Missing Critical Features

**No formal error recovery:**
- Problem: Crash save system catches exceptions but doesn't provide user-visible feedback about what failed
- Blocks: Players cannot understand why game crashed. Cannot report meaningful bugs.
- Impact: Each crash creates statistics entry but no diagnostic log
- Fix: Implement detailed error logging to file with timestamp, state, and stack trace.

**No debug mode logging:**
- Problem: God mode provides F1 Lua console but no persistent debug log output
- Blocks: Cannot trace execution for long gameplay sessions
- Impact: Performance issues and subtle bugs invisible until they crash
- Fix: Add optional debug log file (e.g., `debug.log`) that records critical game events.

**No mod API versioning:**
- Problem: Module system loads modules but has no version validation between core and module
- Blocks: Mod developers cannot know if their code is compatible with installed DRL version
- Impact: Modules from different versions conflict silently
- Fix: Implement module dependency checking. Validate module API version matches core.

## Test Coverage Gaps

**No unit tests for Lua engine core:**
- What's not tested: `bin/data/core/being.lua`, `bin/data/core/level.lua`, `bin/data/core/generator.lua` have no automated tests
- Files: All core Lua files
- Risk: Changes to core mechanics break multiple systems without detection
- Priority: High - Core systems affect all gameplay

**No integration tests for level generation:**
- What's not tested: Generator.lua, generators.lua, rooms.lua combinations never tested together before gameplay
- Files: `bin/data/core/generator.lua`, `bin/data/drl/generators.lua`, `bin/data/drl/generator.lua`, `bin/data/drl/rooms.lua`
- Risk: Level generation failures only surface during gameplay
- Priority: High - Levels are primary content

**No Pascal↔Lua boundary tests:**
- What's not tested: Hook system, entity creation, property synchronization never tested in isolation
- Files: `src/drlua.pas`, `src/drlhooks.pas`, `bin/data/core/being.lua`, `bin/data/core/item.lua`
- Risk: Pointer invalidation, data inconsistency issues invisible until gameplay
- Priority: High - Foundation for all game behavior

**No UI integration tests:**
- What's not tested: View stack operations, state transitions, inventory/equipment screens with various item states
- Files: `src/drlplayerview.pas`, `src/drlassemblyview.pas`, `src/drlmainmenuview.pas`
- Risk: UI crashes only appear when specific item/state combinations occur
- Priority: Medium - Affects player experience but not core logic

**No performance regression tests:**
- What's not tested: AI decisions, pathfinding, damage calculations never benchmarked across versions
- Files: `bin/data/core/aitk.lua`, `bin/data/drl/ai.lua`, Pascal combat code
- Risk: Gradual performance degradation undetected
- Priority: Medium - Affects long gameplay sessions

---

*Concerns audit: 2026-02-08*

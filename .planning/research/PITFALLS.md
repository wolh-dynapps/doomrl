# Domain Pitfalls: Python Roguelike Port

**Domain:** FreePascal+Lua Roguelike to Python 3 Port
**Researched:** 2026-02-08
**Confidence:** MEDIUM (based on codebase analysis + training data on Python roguelike patterns)

## Critical Pitfalls

Mistakes that cause rewrites or major issues.

### Pitfall 1: Performance Death by a Thousand Cuts
**What goes wrong:** Game becomes unplayable at 30+ FPS due to accumulated inefficiencies. FOV calculation, pathfinding, and collision detection that run every frame become bottlenecks. DoomRL's FreePascal runs these operations in microseconds; naive Python port runs them in milliseconds.

**Why it happens:** Python is 10-100x slower than compiled Pascal for tight loops. Developers port algorithm-for-algorithm without recognizing the performance cliff. The original does FOV/pathfinding in tight Pascal loops with inline array access; Python versions use list comprehensions, range checks, and attribute lookups that add massive overhead.

**Consequences:**
- FOV calculation drops from <1ms to 50ms+ on 80x50 maps
- Pathfinding for 20 monsters freezes game for 200ms+
- Turn processing becomes sluggish, breaking gameplay feel
- "It worked fine in my 10x10 test dungeon" but fails on real game-sized levels

**Prevention:**
1. **Benchmark early with real-world data** — Test FOV on 80x50 maps with 40+ monsters, not toy examples
2. **Profile before optimizing** — Use `cProfile` to find actual bottlenecks, not assumed ones
3. **Use NumPy for grid operations** — 2D arrays, FOV calculations, flood fills all benefit from vectorization
4. **Cache aggressively** — FOV results, pathfinding maps, valid move lists
5. **Consider tcod's built-in algorithms** — Its FOV and pathfinding are C-based and 50-100x faster than pure Python

**Detection:**
- Frame time >16ms (60 FPS threshold) during normal gameplay
- Profiler shows >5% time in FOV, pathfinding, or collision detection
- Gameplay feels "laggy" despite high FPS counter
- Fan spins up during dungeon exploration (CPU pegged)

**Phase:** Foundation phase must establish performance budget and profiling workflow. Entity/Combat phase is where this typically surfaces.

---

### Pitfall 2: Hook System Reimplemented Wrong
**What goes wrong:** DoomRL has 68+ hooks that chain through Trait→Being→Item→Level→Module→Challenge→Core. Port attempts to replicate this with Python callbacks but creates an unmaintainable mess of global registries, order-dependent side effects, and debugging nightmares.

**Why it happens:** FreePascal's hook system leverages Pascal's procedural type system and manual memory management. Direct Python port creates circular imports (level imports being imports item imports level), order-dependent registration, and hooks that mysteriously don't fire due to registration timing. The Lua component adds another layer: the original lets Lua override hooks dynamically; Python ports often hard-code this, losing content flexibility.

**Consequences:**
- Circular import hell forces workarounds like late imports or global registries
- Hook execution order becomes non-deterministic (dict iteration order pre-3.7, set iteration always)
- Debugging "why didn't this hook fire?" takes hours
- Modding becomes impossible because hook priority chain is hard-coded
- Save/load breaks because hook registry state isn't serialized

**Prevention:**
1. **Use observer pattern with explicit priority** — Not raw callbacks. `HookManager.register(hook_type, priority, callable)`
2. **Avoid circular imports through abstraction** — Hook manager doesn't import entity types, entities register themselves
3. **Document hook execution order** — Make it deterministic and visible: `HOOK_ON_DIE: trait(pri=10) → being(pri=20) → item(pri=30) → level(pri=40)`
4. **Test hook chains explicitly** — Unit tests that verify hook A runs before hook B
5. **Consider signal/slot libraries** — `blinker` or `python-signals` handle priority, weak references, thread safety

**Detection:**
- Import errors mentioning circular dependencies
- Hooks firing in wrong order (trait happens after being)
- "It works locally but not after save/load"
- Grep for `import` at function scope (late import smell)
- Hook-related bugs cluster around save/load features

**Phase:** Architecture phase must design this system. Deferred to content phase causes rewrite.

---

### Pitfall 3: The Lua Content Conversion Disaster
**What goes wrong:** Converting 50+ Lua content files to YAML/JSON seems straightforward. But Lua tables are executable code: they call functions, reference other tables, use metatables, and embed logic. Naive YAML conversion loses this dynamism, forcing logic into Python code and scattering content definition across two languages.

**Why it happens:** Developers see `beings.lua` as "data" and convert to YAML 1:1. But Lua tables like:
```lua
register_being {
  id = "former",
  callbacks = { OnDie = function(self) explosion(self.coord, 2) end },
  hp = dice.roll("3d6+10")
}
```
Can't be expressed in YAML. The port either:
1. Moves logic to Python (making content scattered and hard to mod)
2. Adds a Python eval()-like mechanism (security/sandboxing nightmare)
3. Creates a custom DSL (wheel reinvention)

**Consequences:**
- Content definition split between YAML (stats) and Python (behavior)
- Modding requires Python knowledge, not just data editing
- Content designers can't test changes without rebuilding
- Migration takes 10x longer than estimated
- "Just this one special case" grows to dozens of special cases

**Prevention:**
1. **Keep Lua for content** — Python 3 can embed Lua 5.1 via `lupa`. Content stays in Lua, engine in Python
2. **If YAML, establish content DSL early** — Define callback syntax (`OnDie: "explosion:radius=2"`) and implement interpreter before migrating content
3. **Separate data from logic** — Stats in YAML, behaviors in Python classes. `being_behaviors.py` has `FormerBehavior` class, YAML references it
4. **Prototype with 5 items** — Convert 5 beings/items fully before committing to approach
5. **Accept not-quite-YAML** — YAML with `!python/` tags for complex types is fine if documented

**Detection:**
- Content files have `# TODO: how do we express this in YAML?` comments
- Growing list of "special case" handlers in content loader
- Modders complaining they need to edit Python code
- Content PRs touch both YAML and Python files
- "Just use Python" discussions appearing frequently

**Phase:** Content Migration phase. Wrong choice here forces partial rewrite later.

---

### Pitfall 4: Save/Load State Explosion
**What goes wrong:** Python's `pickle` seems perfect for save files. Then you hit: pickle version incompatibility between Python versions, non-deterministic object ordering breaking save validation, pickle files bloating to 10MB+, and the horror of "save file corrupted" bug reports you can't reproduce.

**Why it happens:** FreePascal has explicit serialization with typed binary streams. You write fields in order, read them back in order, version mismatches are explicit. Python's pickle is "just serialize everything" magic that breaks when:
- Class definition changes (renamed field = corrupted save)
- Object graph has cycles (pickle handles it, but wastes space)
- You pickle functions/lambdas (they're unpicklable if module changed)
- Random number generator state affects iteration order

**Consequences:**
- Save files break between game versions (players lose progress)
- Save files are 10MB for a few hundred entities (original: 500KB)
- "Save corrupted" bugs that vanish when you try to reproduce them
- Can't inspect save files without loading them (can't debug reports)
- Cross-platform saves don't work (Windows pickle ≠ Linux pickle for some types)

**Prevention:**
1. **Use explicit serialization** — JSON/YAML with custom encoders. `entity.to_dict()` / `entity.from_dict()` pattern
2. **Version save format explicitly** — `{"version": 3, "data": {...}}` and write migration code
3. **Save only IDs, not objects** — `{"monster_uid": 12345}` not `{"monster": <pickled Monster>}`
4. **Test save/load in CI** — Generate save, load it, verify game state matches
5. **Make saves human-readable** — JSON lets you debug save corruption reports

**Detection:**
- Save file size >1MB for early-game saves
- "Loading..." takes >2 seconds
- Version upgrade breaks old saves with cryptic errors
- Can't open save file in text editor to inspect it
- Bug reports include "save corrupted" but no repro steps

**Phase:** Core Systems phase must define serialization strategy before entities have complex state.

---

### Pitfall 5: tcod Rendering Model Mismatch
**What goes wrong:** DoomRL has two renderers: console (text) and tiles (graphics). tcod seems perfect since it supports both. But tcod's rendering model doesn't match DoomRL's: DoomRL renders to layers (HUD, map, effects, messages), tcod renders to consoles. Naive port creates 10+ tcod consoles, blits them in wrong order, and wonders why UI flickers or is slow.

**Why it happens:** FreePascal's custom rendering uses explicit Z-order layers that compose once per frame. tcod uses a console-stacking model where you blit consoles to each other. Developers create one console per layer, blit them all every frame, and don't realize tcod is redrawing the entire screen 10+ times per frame.

**Consequences:**
- Rendering drops from 60fps to 30fps for "no reason"
- UI elements draw in wrong order (tooltips under buttons)
- Terminal flickers on some platforms
- Character generation menu shows old content bleeding through
- "Works in tiles mode, broken in ASCII" or vice versa

**Prevention:**
1. **One root console, compose before presenting** — Build frame in memory, present once
2. **Use tcod's context system properly** — Modern tcod (2.x+) uses contexts, not console blitting
3. **Separate logical layers from rendering** — Layer stack in Python, flatten to single console/context for rendering
4. **Test on target platforms early** — Windows Terminal, Linux terminal, and macOS Terminal.app have different behaviors
5. **Profile rendering separately** — Frame time should be <5ms for ASCII, <10ms for tiles

**Detection:**
- Frame profiler shows tcod blit operations taking >5ms
- Screen flickers during updates
- UI elements appear in wrong Z-order
- "works in fullscreen, broken in windowed" bugs
- Rendering code has nested console.blit() calls

**Phase:** Rendering phase. Getting this wrong requires rewrite of all UI code.

---

## Moderate Pitfalls

### Pitfall 6: Random Number Generation State Mismanagement
**What goes wrong:** DoomRL's RNG is deterministic for combat (predictable damage ranges) but roguelike community expects seeded runs for challenge competition. Python port uses `random.random()` globally, making runs non-reproducible and breaking demo playback/challenge verification.

**Prevention:**
- Use separate RNG instances: `combat_rng`, `generation_rng`, `cosmetic_rng`
- Seed from game state, not system time
- Store RNG state in save files
- Test that loading a save produces identical outcomes

**Detection:**
- Players report "same seed, different results"
- Can't reproduce reported bugs
- Speedrun community can't verify runs

**Phase:** Core Systems phase establishes RNG policy. Retrofitting is painful.

---

### Pitfall 7: Type Confusion Bugs from Lua→Python
**What goes wrong:** Lua is dynamically typed and forgives type errors (1 + "2" = 3). Python 3 is strict. Original Lua content does `being.hp = "15"` (string) and math works. Python version crashes with TypeError.

**Prevention:**
- Use `mypy` or similar for static type checking
- Add type coercion layer at content load time
- Write content schema validators (enforce `hp: int`, not `hp: str`)
- Test content loading with validation suite

**Detection:**
- TypeError crashes during content loading
- "works in debug, crashes in production" (missing validation)
- Content files have type inconsistencies

**Phase:** Content Migration phase must validate types aggressively.

---

### Pitfall 8: Memory Leaks from Circular References
**What goes wrong:** Entity graph (beings have items, items reference beings, levels reference both) creates reference cycles. Python's GC handles simple cases, but tcod objects + closures in hooks create leaks. Game RAM usage grows from 50MB to 500MB after 1 hour.

**Prevention:**
- Use `weakref` for back-references (item.owner → being)
- Explicitly break cycles on entity destruction
- Profile memory with `memory_profiler`
- Test long play sessions (1000+ turns)

**Detection:**
- RAM usage grows >100MB/hour during normal play
- Memory profiler shows growing entity counts
- Game slows down after extended play

**Phase:** Entity phase must establish ownership patterns. Hard to retrofit.

---

### Pitfall 9: FOV/Pathfinding Algorithm Naivety
**What goes wrong:** Implementing FOV as "check every cell in radius" is O(n²) and acceptable in Pascal, unacceptable in Python. Pathfinding with recursive flood-fill stack overflows on large open maps.

**Prevention:**
- Use tcod's built-in FOV (`tcod.map.compute_fov`) — it's C-based and fast
- Use tcod's dijkstra maps for pathfinding
- If custom implementation needed, use NumPy + iterative algorithms
- Profile with worst-case maps (80x50 fully open room)

**Detection:**
- Game freezes when entering large rooms
- Profiler shows FOV/pathfinding >10% of frame time
- Stack overflow errors during pathfinding

**Phase:** Level/Map phase. Discovering this late requires algorithm rewrite.

---

### Pitfall 10: Collision Detection Every Frame
**What goes wrong:** Checking collision between player and every item/monster every frame (60 FPS × 100 entities = 6000 checks/second) is unnecessary. Original batches checks to action resolution.

**Prevention:**
- Check collision only when entities move
- Use spatial hashing or grid-based lookup (coordinate → entity map)
- Cache "entities at position" queries

**Detection:**
- Profiler shows collision checks in hot path
- Frame time spikes with entity count
- Game slows with >50 entities on screen

**Phase:** Entity/Movement phase.

---

## Minor Pitfalls

### Pitfall 11: Over-Engineering Too Early
**What goes wrong:** Designing complex ECS (Entity Component System) architecture before proving basic gameplay works. Spend 3 months on "perfect" architecture, never ship.

**Prevention:** Start with simple OOP. Refactor to ECS only if performance demands it.

**Phase:** Architecture phase.

---

### Pitfall 12: Input Handling Fragmentation
**What goes wrong:** Input handling scattered across views, commands, and game loop. Leads to "hotkey X works in menu but not in game" bugs.

**Prevention:** Centralize input binding. Single `InputHandler` class that maps keys → commands.

**Phase:** Core Systems phase.

---

### Pitfall 13: Unicode Handling Issues
**What goes wrong:** Original is ASCII-only. Python 3 is Unicode. Mixing leads to "mojibake" in player names, item descriptions, messages.

**Prevention:** UTF-8 everywhere. Validate content files are UTF-8. Test with non-ASCII strings.

**Phase:** Content Migration phase.

---

### Pitfall 14: Configuration File Format Churn
**What goes wrong:** Starting with INI, migrating to JSON, then to YAML wastes time.

**Prevention:** Pick one format (JSON for simplicity, YAML for readability) and commit.

**Phase:** Bootstrap phase.

---

### Pitfall 15: Not Using tcod's Event System
**What goes wrong:** Polling input manually (`tcod.console_check_for_keypress`) is deprecated and fragile.

**Prevention:** Use `tcod.event` system from day 1. It's the modern API.

**Phase:** Core Systems phase.

---

## Phase-Specific Warnings

| Phase Topic | Likely Pitfall | Mitigation |
|-------------|---------------|------------|
| Architecture | Over-designing ECS | Start simple, profile before optimizing |
| Core Systems | Save/load with pickle | Use explicit JSON serialization |
| Rendering | Multiple tcod consoles | Single root console/context |
| Entity System | Circular references | Use weakref for back-references |
| Combat | RNG not seeded | Separate RNG instances with explicit seeds |
| Level Generation | FOV too slow | Use tcod's built-in FOV |
| Content Migration | Lua→YAML logic loss | Keep Lua or design callback DSL early |
| AI/Pathfinding | O(n²) pathfinding | Use tcod dijkstra or spatial hashing |
| Performance Opt | Premature optimization | Profile real workloads, not toy examples |
| Testing | No save/load tests | CI tests that save, load, verify state |

---

## Research Confidence & Gaps

**Confidence breakdown:**
- **Performance pitfalls:** MEDIUM-HIGH (based on codebase analysis + Python roguelike patterns from training data)
- **Hook system:** HIGH (analyzed actual DoomRL hook implementation in drlhooks.pas)
- **Lua content conversion:** HIGH (examined bin/data/core/ Lua structure)
- **Save/load:** MEDIUM (based on common Python serialization patterns, couldn't verify original implementation details)
- **tcod specifics:** MEDIUM (training data on tcod 2.x patterns, but couldn't verify current 2026 API status)

**Gaps requiring validation:**
1. Current tcod 2.x (2026) API — training data from 2024/2025. May need official docs review
2. Python 3.11+ performance characteristics — JIT improvements may affect some performance pitfalls
3. Modern Lua embedding options (`lupa` vs alternatives) — need Context7/official docs check
4. Specific save file size benchmarks — need empirical testing

**LOW confidence areas flagged:**
- Specific tcod performance numbers (stated "50ms+" but varies by hardware)
- "10-100x slower" Python vs Pascal (rule-of-thumb, not benchmark)

**Sources:**
- DoomRL codebase analysis (HIGH confidence): `/home/olhasquew/doomrl/src/drlhooks.pas`, `/home/olhasquew/doomrl/src/drlbase.pas`, `/home/olhasquew/doomrl/bin/data/core/*.lua`
- Training data on Python roguelike development patterns (MEDIUM confidence)
- Training data on tcod library usage (MEDIUM confidence, may be outdated)

**Recommendation:** Validate tcod API specifics and Python performance characteristics with current official documentation before roadmap finalization.

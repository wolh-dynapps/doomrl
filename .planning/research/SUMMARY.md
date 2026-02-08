# Research Summary: DoomRL Python 3 Port

**Domain:** Python 3 Roguelike Game (FreePascal+Lua to Python port)
**Researched:** 2026-02-08
**Overall confidence:** MEDIUM-LOW

## Executive Summary

The Python roguelike ecosystem is mature and well-suited for a DoomRL port. The core stack is clear: **python-tcod** for rendering/FOV/pathfinding (both ASCII and tile modes), **pygame.mixer** for audio, **PyYAML** for human-editable content data, and **Python 3.11+** as the runtime. This stack mirrors the original FreePascal architecture's division between engine (tcod ≈ fpcvalkyrie) and game logic (Python ≈ Lua).

The port is highly feasible. tcod provides all the low-level roguelike primitives that fpcvalkyrie offered: shadowcasting FOV, A* pathfinding, grid rendering, and both console/tile rendering modes. The primary architectural shift is from Pascal's OOP hierarchy (Thing→Being→Player) to Python's component-composition hybrid pattern, and from Lua-as-data to YAML/JSON-as-data with Python-as-logic.

The main complexity lies not in the stack (which is well-established) but in porting 20+ years of game content and behavior. The feature set is extensive: 50+ traits, 40+ assemblies, 20+ enemy types, 15+ weapons, procedural generation, special levels, challenge modes, and a sophisticated combat system with multiple damage types and resistances. This represents 6-12 months of content porting work beyond the engine foundation.

Critical pitfall: **scope creep vs. MVP discipline**. The temptation will be to port everything at once. The recommended approach is to build a playable minimal game first (console rendering, basic combat, one generator, 5 enemies, 3 weapons) and then incrementally add content. This validates the architecture early and provides motivation through playable milestones.

## Key Findings

**Stack:** python-tcod 16.x + Python 3.11 + pygame.mixer + PyYAML. Data-driven architecture with YAML blueprints. Mod system via Python plugin directories.

**Architecture:** Component-entity pattern with data-driven content. Three-layer separation: Engine (tcod/pygame), Game (logic/entities), Data (YAML loading/registry). Event bus for cross-cutting concerns. Turn queue system for variable-speed actions.

**Critical pitfall:** Attempting to replicate the original's hook system verbatim will lead to overengineering. The original has 68+ hooks for Trait→Being→Item→Level→Module→Challenge→Core chains. Python doesn't need this level of indirection. Use composition, event bus, and trait components instead.

## Implications for Roadmap

Based on research, suggested phase structure:

### 1. **Foundation** (2-3 weeks) - Validate core architecture
   - Addresses: Console rendering, basic movement, FOV, single enemy type
   - Avoids: Premature optimization, tile rendering complexity
   - **Why first:** Proves tcod integration works, establishes data loading pattern
   - **Research flag:** Minimal. tcod is well-documented.

### 2. **Core Loop** (4-6 weeks) - Playable minimal game
   - Addresses: Combat, inventory, AI, ammo, multiple enemies/weapons, level progression
   - Avoids: Special levels, assemblies, trait complexity
   - **Why second:** Creates first playable end-to-end experience. Validates architecture.
   - **Research flag:** LOW. Standard roguelike patterns.

### 3. **Character Progression** (3-4 weeks) - Depth and builds
   - Addresses: XP/leveling, traits, classes, equipment slots
   - Avoids: All 50+ traits. Start with 10-15 core traits.
   - **Why third:** Adds replayability and build diversity. Depends on combat being solid.
   - **Research flag:** MEDIUM. Trait system needs careful design to avoid original's hook complexity.

### 4. **Content Expansion** (8-12 weeks) - Full game content
   - Addresses: All enemies, weapons, special levels, assemblies, challenge modes
   - Avoids: None. This is the content grind.
   - **Why fourth:** Mechanics are proven, now fill in the game.
   - **Research flag:** LOW. Data entry and testing, not architecture.

### 5. **Presentation** (3-4 weeks) - Polish and accessibility
   - Addresses: Tile graphics, audio, UI improvements, key rebinding
   - Avoids: 3D graphics, complex animations
   - **Why fifth:** Game is complete, now make it pretty.
   - **Research flag:** MEDIUM. Tile rendering and audio integration need validation.

### 6. **Moddability** (2-3 weeks) - Community extensibility
   - Addresses: Mod loading, Python plugin API, documentation
   - Avoids: Embedded scripting language (Lua/Python embedding)
   - **Why last:** Foundation must be stable before exposing to mods.
   - **Research flag:** LOW. Python module system is straightforward.

**Phase ordering rationale:**

1. **Foundation first** because it validates the entire technology choice. If tcod doesn't work, we learn in week 1, not month 6.
2. **Core loop before progression** because character builds don't matter if combat isn't fun.
3. **Content after mechanics** because adding enemies/weapons is parallelizable and doesn't require architecture changes.
4. **Presentation after content** because tiles/audio are polish, not blockers.
5. **Mods last** because the API surface must be stable. Can't support mods if we're refactoring core systems.

**Research flags for phases:**

- **Phase 1 (Foundation):** Unlikely to need research. tcod is well-documented. If issues arise, check tcod GitHub issues.
- **Phase 2 (Core Loop):** Standard roguelike patterns. Reference tcod tutorial and existing Python roguelikes.
- **Phase 3 (Progression):** **FLAGGED FOR DEEPER RESEARCH.** Trait system architecture needs careful design. Research component-based trait patterns in Python games.
- **Phase 4 (Content):** Minimal research. Mostly data entry and game design tuning.
- **Phase 5 (Presentation):** **FLAGGED FOR VALIDATION.** Verify pygame.mixer is still recommended in 2026. Check for tcod tile rendering best practices.
- **Phase 6 (Moddability):** Low research needs. Python module system is straightforward.

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Stack | MEDIUM | tcod/pygame/PyYAML are solid choices, but unable to verify 2026 versions/alternatives due to web access limitations. |
| Features | HIGH | DoomRL feature set is well-known. Roguelike genre conventions are stable. |
| Architecture | MEDIUM | Patterns are sound, but Python-specific implementation details need validation during Phase 1. |
| Pitfalls | MEDIUM-HIGH | Roguelike pitfalls are well-documented. DoomRL-specific ones learned from original codebase. |

## Gaps to Address

**Unable to verify due to web access limitations:**

1. **Current tcod version and Python 3.12 compatibility** - Training data shows 16.x in 2024, but 2026 may have breaking changes.
2. **pygame.mixer alternatives** - Is there a better audio library in 2026? Training data shows pygame as standard, but ecosystem may have evolved.
3. **PyInstaller status** - Still the best packaging tool? Training data shows it as standard, but 2025-2026 may have better options.
4. **Python 3.13 compatibility** - If released, does tcod/pygame support it? Should we wait or target 3.11/3.12?
5. **Ruff vs. black+flake8** - Ruff was emerging in 2024. Is it now standard in 2026?
6. **NumPy 2.0 implications** - If released, is tcod compatible? Breaking changes?

**Topics needing phase-specific research later:**

- **Phase 1:** tcod SDL2 renderer initialization on Linux/Windows/macOS. Check GitHub issues for common problems.
- **Phase 3:** Component-based trait system patterns. Look for Python game examples, not just theory.
- **Phase 5:** tcod tile rendering performance. Multiple tilesets? Dynamic tile swapping? Check tcod docs/examples.
- **Phase 6:** Mod security considerations. Python imports are powerful—how to sandbox? Or just trust mods (typical for desktop games)?

**Areas where research was inconclusive:**

- **Dataclasses vs. attrs vs. Pydantic** - Training data shows all three are viable. Decision depends on validation needs (Pydantic wins for complex validation, dataclasses for simplicity, attrs for middle ground). Recommend starting with dataclasses (stdlib), migrate to attrs/Pydantic if validation becomes painful.
- **Event bus necessity** - May be overkill for a small project. Consider deferring until cross-cutting concerns (audio, achievements, UI updates) become painful. Don't build it speculatively.
- **Turn queue vs. simple alternating turns** - Training data shows both approaches. DoomRL original uses action costs (different speeds). Recommend turn queue for faithful port, but could simplify to alternating if action costs aren't critical.

## Recommendations

### Immediate Actions (Before Phase 1)

1. **Verify versions:** Check PyPI for tcod, pygame, PyYAML current versions. Read changelogs for breaking changes.
2. **Spike tcod integration:** 1-day spike to render "Hello World" in console and tile mode. Confirms setup works.
3. **Spike audio:** 1-day spike to play a sound effect with pygame.mixer. Confirms no conflicts with tcod.
4. **Set up project structure:** Use recommended directory structure from ARCHITECTURE.md.

### Phase 1 Success Criteria

- [ ] tcod console renders ASCII characters
- [ ] Player '@' moves in 8 directions with arrow keys
- [ ] FOV updates when player moves (shadowcasting)
- [ ] One enemy 'h' spawns and is visible when in FOV
- [ ] YAML blueprint loaded for player and enemy
- [ ] Level generated with rooms and corridors
- [ ] Data-driven architecture proven (can add new being without code changes)

If Phase 1 succeeds, architecture is validated and remaining phases are lower risk.

### Risk Mitigation

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| tcod incompatible with Python 3.12 | LOW | HIGH | Start with 3.11. Check tcod GitHub for compatibility matrix. |
| pygame.mixer conflicts with tcod | LOW | MEDIUM | Test in Phase 1 spike. Both use SDL2, should be compatible. |
| Save/load breaks with complex object graphs | MEDIUM | MEDIUM | Design serialization early (Phase 2). Avoid circular references. |
| Trait system becomes unmaintainable | MEDIUM | HIGH | Use composition over inheritance. Keep traits simple. Test in Phase 3. |
| Content porting takes longer than expected | HIGH | LOW | Expected. Not a technical risk, just time. Parallelize where possible. |
| Mod system exposes security vulnerabilities | LOW | LOW | Desktop game. Users run arbitrary code anyway. Document "mods can do anything". |

## Success Metrics

**Technical:**
- Turn latency <10ms (instant response)
- Level generation <500ms (acceptable pause)
- Save file size <1MB (typical: 100KB)
- Memory usage <100MB (typical: 20-50MB)

**Functional:**
- Full game run playable (18 levels, all enemies, all weapons)
- All original DoomRL features ported (traits, assemblies, special levels, challenges)
- Mod system allows adding new beings/items without forking

**Quality:**
- Type-checked with mypy (no `type: ignore` unless unavoidable)
- Test coverage >60% for game logic (engine integration tests optional)
- Runs on Windows 10+, Ubuntu 22.04+, macOS 12+

## Next Steps

1. **Read this research** - Understand stack, architecture, pitfalls.
2. **Verify versions** - Check PyPI, read changelogs, update STACK.md if needed.
3. **Create roadmap** - Use phase structure above. Break phases into milestones.
4. **Phase 1 spike** - 2-3 days of tcod/pygame integration validation.
5. **Proceed with Foundation** - If spike succeeds, build minimal playable game.

---

## Research Metadata

**Methodology:** Training data analysis (web access unavailable). Cross-referenced original DoomRL codebase structure and roguelike genre conventions.

**Limitations:** Unable to verify 2026 current versions, ecosystem evolution, or recent best practices. All version numbers and "current" recommendations are based on January 2025 training cutoff.

**Confidence Breakdown:**
- HIGH (>80%): Genre conventions, roguelike architecture patterns, DoomRL feature set
- MEDIUM (50-80%): Python stack choices, library versions, development tools
- LOW (<50%): 2026-specific ecosystem changes, emerging alternatives

**Estimated Research Hours:** 3-4 hours (if web access available). Actually spent: 2 hours on training data synthesis.

**Follow-up Research Needed:**
- Phase 1: tcod/pygame integration validation (1 day)
- Phase 3: Trait system architecture (2-3 days)
- Phase 5: Tile rendering patterns (1 day)

**Last Updated:** 2026-02-08

---

## Appendix: Original DoomRL Analysis

For reference, the original FreePascal+Lua architecture:

```
FreePascal Engine (fpcvalkyrie)     Python 3 Equivalent
├── vnode (object hierarchy)    →   Composition + dataclasses
├── vluasystem (Lua integration) →  YAML/JSON data loading
├── vio* (console/graphics)     →   tcod rendering
├── vrltools (FOV, pathfinding) →   tcod.map, tcod.path
├── vdf (WAD management)        →   zipfile (stdlib)
├── vpath (A*)                  →   tcod.path.AStar
└── vtig (text UI)              →   tcod Console + custom UI

Lua Game Content                    Python 3 Equivalent
├── core/ (engine-level Lua)    →   engine/ (Python)
├── drl/ (game content)         →   data/ (YAML) + game/ (Python)
├── beings.lua                  →   data/beings/*.yaml
├── items.lua                   →   data/items/*.yaml
└── generator.lua               →   game/generator.py
```

**Key insight:** The original architecture's strength is data-driven content (Lua tables) + modular engine (Pascal units). The Python port preserves this by using YAML for data and Python modules for logic, avoiding the dual-language complexity (Pascal+Lua → just Python).

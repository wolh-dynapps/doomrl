# Feature Landscape

**Domain:** Traditional roguelike game (DoomRL-style, tactical turn-based dungeon crawler)
**Researched:** 2026-02-08

## Table Stakes

Features users expect. Missing = product feels incomplete or the port is unfaithful.

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| **Core Game Loop** |
| Turn-based state machine (Start→Menu→Loading→Playing→Quit) | Foundation of all roguelikes; DoomRL's core architecture | Med | State transitions, game loop coordination |
| Permadeath with mortem (death report) | Defining roguelike feature; DoomRL generates detailed mortality reports | Med | Statistics tracking, formatted text output |
| Experience/leveling system | Progression mechanic; DoomRL has 25 levels | Low | XP tracking, level-up triggers |
| Score calculation | Player achievement metric; DoomRL tracks kills, time, difficulty | Low | Scoring formula implementation |
| **Entity System** |
| Thing→Being→Player hierarchy | DoomRL's core object model | Med | Class hierarchy, inheritance patterns |
| Item system (weapons, armor, consumables) | All roguelikes need items | Med | Item types, equipment slots, inventory |
| Monster AI system | Enemies need behavior; DoomRL has aitk.lua toolkit | High | Pathfinding, target selection, behavior trees |
| Equipment slots (weapon, armor, 2x prepared) | DoomRL's specific equipment model | Low | Equip/unequip, slot restrictions |
| **Level/Map System** |
| 2D grid map with cell types (floor, wall, door, stairs) | Standard roguelike map | Med | Map data structure, cell properties |
| Field of View (FOV/vision) | Can't see through walls | Med | Ray casting or shadow casting algorithm |
| Pathfinding (A*) | AI needs to navigate | Med | A* or Dijkstra maps |
| Procedural level generation | Randomized dungeons are core to roguelikes | High | Room templates, corridor generation, BSP |
| Special/fixed levels (boss levels, unique layouts) | DoomRL has 25+ special levels | Med | Level scripts, fixed layouts |
| Level progression (25 levels total) | DoomRL's campaign structure | Low | Level sequencing, difficulty scaling |
| **Combat System** |
| Turn-based combat | Roguelike standard | Med | Action resolution, timing system |
| Damage types (bullet, shrapnel, melee, fire, acid, plasma) | DoomRL has 6+ damage types | Med | Damage calculation, type resistance |
| Resistances and armor | Damage mitigation mechanics | Low | Resistance percentages, armor values |
| Hit chance/accuracy calculation | To-hit mechanics | Low | RNG, accuracy modifiers |
| Ranged combat with line-of-sight | Shooting mechanics | Med | Ray tracing, projectile paths |
| Melee combat | Close-quarters fighting | Low | Adjacent tile attacks |
| Ammo system for ranged weapons | Resource management | Low | Ammo tracking, reload mechanics |
| Explosions with area effects | Rockets, barrels | Med | Area damage, explosion propagation |
| **Character Progression** |
| 3 classes (Marine, Scout, Technician) + hidden Soldier | DoomRL's class system | Med | Class definitions, starting equipment, class-specific abilities |
| 20+ traits (Ironman, Finesse, Hellrunner, etc.) | Character customization | Med | Trait effects, stacking limits, prerequisites |
| 15+ master traits (advanced traits with requirements) | End-game progression | Med | Complex prerequisites, mutual exclusions |
| Perks (item modifiers, alt-fire modes) | Item enhancement system | Med | Perk application, removal hooks |
| 40+ assemblies (weapon/armor crafting) | DoomRL's unique crafting system using mods | High | Mod combinations, assembly recipes, validation |
| Mod system (Power, Bulk, Technical, Agility mods) | Item modification via mods | Med | Mod types, application rules, stacking |
| **Game Modes** |
| Difficulty levels (ITYTD, HNTR, HMP, UV, N!) | DoomRL has 5 difficulty levels | Low | Difficulty modifiers, spawn rates |
| 10+ challenge modes (Angel of Berserk, Angel of 100, etc.) | DoomRL's challenge system | Med | Challenge rules, restrictions, special conditions |
| Badge/medal system (Bronze→Silver→Gold→Platinum→Diamond→Angelic) | Achievement tracking for challenges | Med | Completion conditions, award tiers |
| Dual challenges (e.g., AoB+AoMs) | Advanced challenge combinations | Low | Secondary challenge validation |
| **Content (must be complete for faithful port)** |
| 40+ monster types (former, sergeant, imp, cacodemon, baron, cyberdemon, etc.) | DoomRL has extensive bestiary from Doom | High | Monster definitions, behaviors, spawn rules |
| 60+ weapon types (pistol, shotgun, chaingun, plasma rifle, BFG9000, etc.) | DoomRL's weapon arsenal | Med | Weapon stats, fire modes, ammo types |
| 30+ armor types (armor, boots, special armors) | DoomRL's armor variety | Low | Armor stats, resistances |
| 40+ consumables (medpacks, enviro suits, phase devices) | DoomRL's items | Low | Item effects, use mechanics |
| **UI Systems** |
| Main menu (new game, load, options, high scores, quit) | Standard game menu | Low | Menu navigation, state management |
| In-game HUD (HP, armor, ammo, status) | Real-time game info | Med | HUD rendering, data display |
| Inventory screen | Item management | Med | List display, item actions |
| Character screen (traits, stats, equipment) | Character info | Med | Stats display, trait list |
| Assembly screen | Crafting interface | High | Mod application UI, assembly selection |
| Message log | Combat/event messages | Med | Message queue, color-coded text |
| More/paged views for long text | Help screens, descriptions | Low | Pagination, scrolling |
| Help system | In-game documentation | Low | Help text, navigation |
| **Rendering** |
| Console/ASCII mode | Traditional roguelike display | Med | Character-based rendering, color |
| Graphical/tile mode | Modern roguelike display | Med | Sprite/tile rendering, animations |
| Dual rendering support (switch between modes) | DoomRL supports both | Med | Rendering abstraction layer |
| Smooth rendering for both modes | UI polish | Low | Consistent experience |
| **Audio** |
| Sound effects (gunfire, explosions, monster sounds) | DoomRL has extensive SFX | Med | Sound playback, volume control |
| Music (level themes, boss music) | DoomRL has licensed music | Med | Music playback, looping |
| Audio settings (volume, enable/disable) | User control | Low | Audio configuration |
| **Save/Load** |
| Save game (player state, level state, inventory) | Players expect to save | High | Serialization of all game state |
| Auto-save on exit | Convenience feature | Med | Automatic serialization |
| Load game with state restoration | Load saved games | High | Deserialization, state reconstruction |
| Crash recovery save | DoomRL has crash save feature | Med | Emergency save, recovery on restart |
| **Hook/Event System** |
| 68+ event hooks (OnCreate, OnDie, OnPickup, OnUse, OnKill, etc.) | DoomRL's extensibility backbone | High | Hook registration, chaining, priority |
| Hook chaining (Trait→Being→Item→Level→Module→Challenge→Core) | Event propagation model | High | Priority system, hook execution order |
| Protected Lua calls with error handling | DoomRL's Lua safety | Med | Error isolation, fallback behavior |
| **Module/Mod System** |
| Module discovery and loading | DoomRL has modules/*.module/ system | Med | Module metadata, dependencies |
| Module content override | Mods can replace core content | Med | Content priority, override rules |
| Classic module as example | Template for modders | Low | Example module structure |
| **Debug/Development** |
| God mode (--god flag) | Development testing | Med | Debug commands, cheats |
| Lua console (F1 in god mode) | Runtime inspection/modification | High | REPL, object access |
| Debug commands (F2-F8: regen level, teleport, give items, etc.) | Testing tools | Low | Command handlers |

## Differentiators

Features that set product apart or are improvements enabled by Python. Not expected, but valued.

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| YAML/JSON data instead of Lua tables | Easier for modders to edit; no code knowledge needed | Med | Data file parsing, validation |
| Type-hinted Python data structures | Better IDE support, fewer runtime errors | Low | Python 3.10+ type hints, dataclasses |
| Modern Python packaging (pip install) | Easier distribution than FreePascal binaries | Low | setup.py/pyproject.toml |
| Cross-platform from day one | Python+tcod runs on Win/Linux/macOS | Low | tcod handles platform differences |
| ZIP-based module archives | Standard format vs custom WADs; no encryption overhead | Low | zipfile stdlib usage |
| Better error messages | Python stack traces clearer than Pascal/Lua combo | Low | Exception handling, logging |
| Unit testing infrastructure | Original has no tests; Python enables pytest | Med | Test framework, coverage |
| Hot-reload for data files (dev mode) | Faster iteration during development | Med | File watching, dynamic reloading |
| Modern terminal support (Unicode, true color) | Better rendering on modern terminals | Med | tcod capabilities |
| Improved mod conflict detection | Validate mods before runtime | Med | Dependency resolution, conflict checks |
| Integrated documentation generation | Auto-generate docs from docstrings | Low | Sphinx, mkdocs |
| Cloud save support | Save to cloud storage | Med | Cloud storage API integration |

## Anti-Features

Features to explicitly NOT build.

| Anti-Feature | Why Avoid | What to Do Instead |
|--------------|-----------|-------------------|
| Multiplayer/co-op | DoomRL is single-player; adds massive complexity | Keep single-player focus |
| Steam Workshop integration | Platform lock-in; premature optimization | Use standard module system, document modding |
| IDEA encryption for archives | Legacy from proprietary era; adds no value | Use plain ZIP files |
| Embedded Lua runtime | Moving to Python data files; no need for Lua 5.1 | Convert all Lua tables to YAML/JSON |
| fpcvalkyrie dependency | FreePascal library; replace with tcod + Python equivalents | Use tcod for FOV/pathfinding/rendering |
| Custom OpenGL renderer | tcod provides this; reinventing the wheel | Use tcod's rendering |
| Perl utility scripts (danger_report.pl, item_report.pl) | Legacy tooling; Python can do this natively | Rewrite as Python scripts if needed later |
| Graphical level editor | Nice-to-have, not core; defer indefinitely | Text-based level definitions suffice |
| Replay recording/playback | Complex; not in original DoomRL | Focus on core gameplay first |
| Achievements outside challenge system | Badge system already covers this | Use existing badge/medal system |
| Real-time mode | Changes core gameplay; not DoomRL | Strict turn-based only |
| Mobile/touch support | Input model doesn't translate; different project | Desktop keyboard/mouse only |
| Procedural audio/music generation | Overkill; use existing assets | Licensed music from original |
| In-game mod browser | Premature; need modding ecosystem first | External mod repository (website/GitHub) |
| Social features (leaderboards, ghost data) | Server infrastructure overhead | Local high scores only |

## Feature Dependencies

```
Entity System → Combat System (combat needs entities)
Entity System → Character Progression (traits/perks modify entities)
Map System → FOV/Pathfinding (FOV/path need map data)
Map System → Level Generation (generation creates maps)
Hook System → Module System (modules register hooks)
Hook System → Character Progression (traits/perks use hooks)
Item System → Assembly System (assemblies modify items)
Mod System → Assembly System (assemblies require mods)
Save/Load → ALL systems (must serialize everything)
Rendering → Map System (need map to render)
Rendering → Entity System (render entities on map)
Dual Rendering → Rendering abstraction (both modes use same API)
Challenge System → Game Modes (challenges modify rules)
Badge System → Challenge System (badges track challenge completion)
Content (monsters/items) → Entity System (content needs framework)
Special Levels → Level Generation (special levels are variant generators)
Mortem → Statistics Tracking (death report needs stats)
Debug Tools → Hook System (debug hooks into game state)
```

## MVP Recommendation

Prioritize for faithful port (Phase 1-3):
1. **Core engine**: State machine, game loop, turn-based timing
2. **Entity system**: Thing/Being/Player/Item hierarchy
3. **Map system**: 2D grid, FOV, pathfinding
4. **Basic combat**: Damage calculation, hit chance, ranged/melee
5. **Rendering**: Console mode first (simpler than tiles)
6. **Basic content**: 5-10 monsters, 5-10 weapons, 1 class to prove pipeline
7. **Level generation**: Procedural rooms + corridors for first few levels
8. **Hook system**: Core 20 hooks (OnCreate, OnDie, OnKill, OnAttack, OnUse)
9. **Basic UI**: HUD, inventory, message log
10. **Save/load**: Basic serialization of game state

Defer to Phase 4-6:
- **All content**: Full 40+ monsters, 60+ weapons, 40+ assemblies (needs content pipeline)
- **Graphical rendering**: Tiles mode (console proves architecture first)
- **Audio**: Sound/music (core gameplay works silently)
- **Challenge modes**: Complex game mode variations (core game first)
- **Badge system**: Achievement tracking (gameplay first)
- **Module system**: Mod support (core game first)
- **Special levels**: 25+ unique level scripts (procedural first)
- **Assembly system**: Crafting with mods (complex, needs item system solid)
- **Debug tools**: God mode, Lua console equivalent (dev tools last)
- **Mortem system**: Death reports (core gameplay first, polish later)

Defer indefinitely:
- **Advanced differentiators**: Cloud saves, hot-reload, mod conflict detection (nice-to-have)
- **Documentation generation**: Helpful but not gameplay-critical

## Sources

- DoomRL source code analysis (FreePascal + Lua, /home/olhasquew/doomrl/)
- CLAUDE.md project documentation
- PROJECT.md requirements specification
- bin/data/core/ Lua infrastructure (being.lua, item.lua, level.lua, generator.lua, mortem.lua, aitk.lua)
- bin/data/drl/ game content (beings.lua, items/, traits.lua, perks.lua, assemblies.lua, challenge.lua, klass.lua)
- src/ Pascal source (drlbase.pas, drlhooks.pas, df*.pas, drl*view.pas)
- Direct codebase inspection (2015 lines beings.lua, 1802 lines items.lua, 719 lines traits.lua, 440 lines perks.lua)
- Module system (bin/modules/classic.module/)

**Confidence:** HIGH (based on direct codebase analysis, all features verified in source code)

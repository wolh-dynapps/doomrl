# Requirements: DoomRL Python 3 Port

**Defined:** 2026-02-08
**Core Value:** A fully playable DoomRL experience — a player can start a new game and play a complete run from start to finish with all original content working correctly.

## v1 Requirements

Requirements for the complete faithful port. Each maps to roadmap phases.

### Engine

- [ ] **ENG-01**: Game implements state machine (Start→Menu→Loading→Playing→Saving→NextLevel→Quit→Finished)
- [ ] **ENG-02**: Turn-based game loop processes player and NPC actions with time costs
- [ ] **ENG-03**: Event/hook system supports 68+ hook types with priority chaining (Trait→Being→Item→Level→Module→Challenge→Core)
- [ ] **ENG-04**: Game state serializes to JSON for save/load with version migration
- [ ] **ENG-05**: Crash recovery auto-saves game state on exception

### Entity System

- [ ] **ENT-01**: Entity hierarchy: Thing→Being→Player, Item with properties
- [ ] **ENT-02**: Being has HP, armor, speed, position, and action capabilities
- [ ] **ENT-03**: Player has inventory, equipment slots (weapon, armor, 2x prepared), and XP
- [ ] **ENT-04**: Item system supports weapons, armor, consumables, and ammo types
- [ ] **ENT-05**: Monster AI uses pathfinding, target selection, and behavior patterns

### Map/Level

- [ ] **MAP-01**: 2D grid map with cell types (floor, wall, door, stairs, fluids)
- [ ] **MAP-02**: Field of View using tcod shadowcasting
- [ ] **MAP-03**: A* pathfinding via tcod for AI navigation
- [ ] **MAP-04**: Procedural level generation with rooms, corridors, and templates
- [ ] **MAP-05**: 25+ special/fixed levels with scripted layouts and events
- [ ] **MAP-06**: Level progression through 25 dungeon levels

### Combat

- [ ] **CMB-01**: Damage types: bullet, shrapnel, melee, fire, acid, plasma
- [ ] **CMB-02**: Resistance and armor system reduces incoming damage by type
- [ ] **CMB-03**: Ranged combat with line-of-sight, accuracy, and projectiles
- [ ] **CMB-04**: Melee combat with adjacent-tile attacks
- [ ] **CMB-05**: Ammo system with multiple ammo types and reloading
- [ ] **CMB-06**: Explosions with area-of-effect damage and knockback

### Character Progression

- [ ] **PRG-01**: 3 player classes (Marine, Scout, Technician) + hidden Soldier class
- [ ] **PRG-02**: 20+ traits selectable on level-up with prerequisites
- [ ] **PRG-03**: 15+ master traits with complex prerequisite chains
- [ ] **PRG-04**: Perk system for item modifiers and alt-fire modes
- [ ] **PRG-05**: 4 mod types (Power, Bulk, Technical, Agility) applicable to items
- [ ] **PRG-06**: 40+ assembly recipes for weapon/armor crafting from mods

### Game Modes

- [ ] **GMD-01**: 5 difficulty levels (ITYTD, HNTR, HMP, UV, Nightmare)
- [ ] **GMD-02**: 10+ challenge modes (Angel of Berserk, Angel of 100, etc.)
- [ ] **GMD-03**: Dual challenge combinations
- [ ] **GMD-04**: Badge/medal system (Bronze→Silver→Gold→Platinum→Diamond→Angelic)

### Content

- [ ] **CON-01**: 40+ monster types with unique behaviors and stats
- [ ] **CON-02**: 60+ weapon types with distinct mechanics
- [ ] **CON-03**: 30+ armor types with resistances
- [ ] **CON-04**: 40+ consumable items with effects
- [ ] **CON-05**: All content defined in YAML/JSON data files

### UI

- [ ] **UI-01**: Main menu (new game, load, options, high scores, quit)
- [ ] **UI-02**: In-game HUD (HP, armor, ammo, status, messages)
- [ ] **UI-03**: Inventory screen with item actions
- [ ] **UI-04**: Character screen (traits, stats, equipment)
- [ ] **UI-05**: Assembly/crafting interface
- [ ] **UI-06**: Message log with color-coded messages
- [ ] **UI-07**: Help system with in-game documentation

### Rendering

- [ ] **RND-01**: Console/ASCII rendering via tcod
- [ ] **RND-02**: Graphical/tile rendering via tcod
- [ ] **RND-03**: Player can switch between rendering modes

### Audio

- [ ] **AUD-01**: Sound effects for combat, items, monsters, and environment
- [ ] **AUD-02**: Music playback with level-appropriate tracks
- [ ] **AUD-03**: Audio settings (volume, enable/disable)

### Mod System

- [ ] **MOD-01**: Module discovery from directories and ZIP archives
- [ ] **MOD-02**: Modules can add or override game content
- [ ] **MOD-03**: Module metadata with dependencies and versioning

### Debug/Mortem

- [ ] **DBG-01**: God mode with debug commands (teleport, give items, heal, etc.)
- [ ] **DBG-02**: Runtime console for inspecting/modifying game state
- [ ] **MRT-01**: Mortem (death report) generation with run statistics
- [ ] **MRT-02**: Memorial file generation

## v2 Requirements

Deferred to future release. Tracked but not in current roadmap.

### Enhancements

- **ENH-01**: Hot-reload for data files during development
- **ENH-02**: Cloud save support
- **ENH-03**: Mod conflict detection and validation
- **ENH-04**: Auto-generated documentation from content files
- **ENH-05**: Modern terminal support (Unicode, true color)

## Out of Scope

Explicitly excluded. Documented to prevent scope creep.

| Feature | Reason |
|---------|--------|
| Multiplayer/co-op | DoomRL is single-player; massive complexity |
| Steam Workshop integration | Platform lock-in; premature |
| IDEA encryption for archives | Legacy; no value over ZIP |
| Embedded Lua runtime | Content moves to YAML/JSON, scripting to Python |
| fpcvalkyrie dependency | Replaced by tcod + Python equivalents |
| Custom OpenGL renderer | tcod provides this |
| Graphical level editor | Not core; text-based definitions suffice |
| Replay recording/playback | Complex; not in original |
| Mobile/touch support | Different input model; different project |
| Real-time mode | Changes core gameplay |
| Social features (leaderboards) | Server infrastructure overhead |

## Traceability

Which phases cover which requirements. Updated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| ENG-01 | Phase 1 | Pending |
| ENG-02 | Phase 1 | Pending |
| ENG-03 | Phase 1 | Pending |
| ENG-04 | Phase 1 | Pending |
| ENG-05 | Phase 1 | Pending |
| ENT-01 | Phase 1 | Pending |
| ENT-02 | Phase 1 | Pending |
| ENT-03 | Phase 1 | Pending |
| ENT-04 | Phase 1 | Pending |
| ENT-05 | Phase 1 | Pending |
| MAP-01 | Phase 1 | Pending |
| MAP-02 | Phase 1 | Pending |
| MAP-03 | Phase 1 | Pending |
| MAP-04 | Phase 1 | Pending |
| MAP-05 | Phase 3 | Pending |
| MAP-06 | Phase 1 | Pending |
| CMB-01 | Phase 1 | Pending |
| CMB-02 | Phase 1 | Pending |
| CMB-03 | Phase 1 | Pending |
| CMB-04 | Phase 1 | Pending |
| CMB-05 | Phase 1 | Pending |
| CMB-06 | Phase 1 | Pending |
| PRG-01 | Phase 2 | Pending |
| PRG-02 | Phase 2 | Pending |
| PRG-03 | Phase 2 | Pending |
| PRG-04 | Phase 2 | Pending |
| PRG-05 | Phase 2 | Pending |
| PRG-06 | Phase 2 | Pending |
| GMD-01 | Phase 3 | Pending |
| GMD-02 | Phase 3 | Pending |
| GMD-03 | Phase 3 | Pending |
| GMD-04 | Phase 3 | Pending |
| CON-01 | Phase 3 | Pending |
| CON-02 | Phase 3 | Pending |
| CON-03 | Phase 3 | Pending |
| CON-04 | Phase 3 | Pending |
| CON-05 | Phase 1 | Pending |
| UI-01 | Phase 1 | Pending |
| UI-02 | Phase 1 | Pending |
| UI-03 | Phase 1 | Pending |
| UI-04 | Phase 2 | Pending |
| UI-05 | Phase 2 | Pending |
| UI-06 | Phase 1 | Pending |
| UI-07 | Phase 3 | Pending |
| RND-01 | Phase 1 | Pending |
| RND-02 | Phase 4 | Pending |
| RND-03 | Phase 4 | Pending |
| AUD-01 | Phase 4 | Pending |
| AUD-02 | Phase 4 | Pending |
| AUD-03 | Phase 4 | Pending |
| MOD-01 | Phase 4 | Pending |
| MOD-02 | Phase 4 | Pending |
| MOD-03 | Phase 4 | Pending |
| DBG-01 | Phase 4 | Pending |
| DBG-02 | Phase 4 | Pending |
| MRT-01 | Phase 4 | Pending |
| MRT-02 | Phase 4 | Pending |

**Coverage:**
- v1 requirements: 53 total
- Mapped to phases: 53
- Unmapped: 0 ✓

**Phase Distribution:**
- Phase 1 (Foundation & Core Loop): 27 requirements
- Phase 2 (Character Progression): 8 requirements
- Phase 3 (Content & Modes): 9 requirements
- Phase 4 (Polish & Extensibility): 9 requirements

---
*Requirements defined: 2026-02-08*
*Last updated: 2026-02-08 after roadmap creation*

# Roadmap: DoomRL Python 3 Port

## Overview

This roadmap transforms a 20-year FreePascal+Lua roguelike into a modern Python 3 codebase. The port moves through four phases: establishing a playable foundation with core combat and movement, adding character progression systems that enable build diversity, expanding to full game content with all monsters/items/modes, and polishing with audio/rendering modes/moddability. Each phase delivers a verifiable capability, ensuring the final product is a complete, faithful DoomRL experience.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3, 4): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

- [ ] **Phase 1: Foundation & Core Loop** - Playable minimal game with combat, movement, and basic progression
- [ ] **Phase 2: Character Progression** - Classes, traits, perks, and assemblies enable build diversity
- [ ] **Phase 3: Content & Modes** - Full game content with all monsters, items, levels, and challenge modes
- [ ] **Phase 4: Polish & Extensibility** - Audio, rendering modes, mod system, and death reports

## Phase Details

### Phase 1: Foundation & Core Loop
**Goal**: A player can start a new game, move through procedurally generated levels, fight enemies with weapons and ammo, manage inventory, die and see why, and save/load their progress.

**Depends on**: Nothing (first phase)

**Requirements**: ENG-01, ENG-02, ENG-03, ENG-04, ENG-05, ENT-01, ENT-02, ENT-03, ENT-04, ENT-05, MAP-01, MAP-02, MAP-03, MAP-04, MAP-06, CMB-01, CMB-02, CMB-03, CMB-04, CMB-05, CMB-06, CON-05, UI-01, UI-02, UI-03, UI-06, RND-01

**Success Criteria** (what must be TRUE):
  1. User can start new game from main menu and create a character
  2. User can move through procedurally generated rooms/corridors with FOV updating
  3. User can attack enemies with weapons (ranged and melee), consume ammo, and reload
  4. User can pick up items, view inventory, equip weapons/armor, and drop items
  5. User can progress through multiple dungeon levels using stairs
  6. User can save game state and resume from the saved position
  7. User can die in combat and see a basic death report explaining cause of death
  8. Game crashes are auto-saved for recovery

**Plans:** 8 plans in 5 waves

Plans:
- [ ] 01-01-PLAN.md — Project foundation, engine core, state machine, hook system
- [ ] 01-02-PLAN.md — Entity hierarchy (Thing/Being/Player/Item) and YAML data layer
- [ ] 01-03-PLAN.md — Map system, FOV, pathfinding, renderer, BSP level generation
- [ ] 01-04-PLAN.md — Input system (rebindable keybindings), UI (messages, HUD, menu)
- [ ] 01-05-PLAN.md — Combat system (ranged, melee, damage types, ammo, explosions)
- [ ] 01-06-PLAN.md — Monster AI, turn scheduler, inventory and equipment system
- [ ] 01-07-PLAN.md — Game flow, level progression, tab-targeting, confirmation prompts
- [ ] 01-08-PLAN.md — Save/load (permadeath), crash recovery, death mortem report

### Phase 2: Character Progression
**Goal**: Players can choose classes, gain levels, select traits to specialize builds, apply mods to items, and craft assemblies for unique equipment.

**Depends on**: Phase 1

**Requirements**: PRG-01, PRG-02, PRG-03, PRG-04, PRG-05, PRG-06, UI-04, UI-05

**Success Criteria** (what must be TRUE):
  1. User can select from 3 classes at game start, each with distinct starting equipment and stat bonuses
  2. User can gain experience from kills and level up to select traits
  3. User can view character screen showing traits, stats, and equipment
  4. User can apply mods (Power, Bulk, Technical, Agility) to weapons and armor
  5. User can craft assemblies from modded items using the assembly interface
  6. User can unlock master traits by meeting prerequisite chains

**Plans**: TBD

Plans:
- [ ] 02-01: TBD

### Phase 3: Content & Modes
**Goal**: All DoomRL content is present — every monster, weapon, armor piece, consumable, special level, difficulty setting, and challenge mode from the original works correctly.

**Depends on**: Phase 2

**Requirements**: MAP-05, GMD-01, GMD-02, GMD-03, GMD-04, CON-01, CON-02, CON-03, CON-04, UI-07

**Success Criteria** (what must be TRUE):
  1. User encounters all 40+ monster types with original behaviors and AI patterns
  2. User can find and use all 60+ weapon types and 30+ armor types
  3. User can find and consume all 40+ consumable items with correct effects
  4. User can play 25+ special/fixed levels with scripted layouts
  5. User can select difficulty levels (ITYTD through Nightmare) affecting enemy stats
  6. User can enable challenge modes (Angel of Berserk, Angel of 100, etc.) with rule modifications
  7. User can combine two challenges and earn badges based on performance
  8. User can access in-game help documentation for game mechanics

**Plans**: TBD

Plans:
- [ ] 03-01: TBD

### Phase 4: Polish & Extensibility
**Goal**: DoomRL feels complete with graphical tiles, sound effects, music, switchable rendering modes, a mod system for community content, and comprehensive death reports.

**Depends on**: Phase 3

**Requirements**: RND-02, RND-03, AUD-01, AUD-02, AUD-03, MOD-01, MOD-02, MOD-03, DBG-01, DBG-02, MRT-01, MRT-02

**Success Criteria** (what must be TRUE):
  1. User can toggle between ASCII console and graphical tile rendering modes
  2. User hears sound effects for combat, items, monsters, and environment events
  3. User hears music that changes based on current level
  4. User can adjust audio volume or disable sound/music via options
  5. User can install mods from directories or ZIP archives that add/override content
  6. User with god mode enabled can use debug commands (teleport, give items, etc.)
  7. User can access runtime console to inspect and modify game state
  8. User receives detailed mortem report on death showing kills, items, traits, and run statistics
  9. User receives memorial text file saved to disk

**Plans**: TBD

Plans:
- [ ] 04-01: TBD

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3 → 4

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Foundation & Core Loop | 0/? | Not started | - |
| 2. Character Progression | 0/? | Not started | - |
| 3. Content & Modes | 0/? | Not started | - |
| 4. Polish & Extensibility | 0/? | Not started | - |

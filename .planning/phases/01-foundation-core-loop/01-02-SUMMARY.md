---
phase: 01-foundation-core-loop
plan: 02
subsystem: entities, data
tags: [python, dataclasses, pydantic, yaml, entities, registry, monsters, items]

# Dependency graph
requires:
  - phase: 01-foundation-core-loop
    plan: 01
    provides: "Engine constants (DamageType, ItemType, EquipSlot enums)"
provides:
  - "Entity hierarchy: Thing→Being→Player, Item"
  - "Data pipeline: YAML→Pydantic→Registry→Entity factories"
  - "6 Phase 1 monsters with exact original stats"
  - "14 Phase 1 items (weapons, armor, ammo, health) with exact original stats"
  - "DiceRoll utility for damage calculation"
affects: [combat, ai, inventory, level-generation, rendering]

# Tech tracking
tech-stack:
  added:
    - pydantic>=2.0.0 (YAML validation)
    - PyYAML>=6.0 (data loading)
  patterns:
    - "Entity hierarchy with dataclasses (Thing base, Being/Item inherit)"
    - "Factory pattern: Entity.from_data(DataModel) creates entities from YAML"
    - "Registry pattern: DataRegistry centralized lookup and filtering"
    - "YAML-driven content: All game content defined in data/*.yaml"

key-files:
  created:
    - src/entities/thing.py (base entity)
    - src/entities/being.py (creatures)
    - src/entities/player.py (player character)
    - src/entities/item.py (items + DiceRoll)
    - src/data/models.py (Pydantic validation models)
    - src/data/loader.py (YAML loading)
    - src/data/registry.py (content registry)
    - data/beings.yaml (6 monsters)
    - data/items.yaml (14 items)
    - requirements.txt (Python dependencies)
  modified:
    - src/entities/__init__.py
    - src/data/__init__.py
    - .gitignore (Python patterns)

key-decisions:
  - "Used Python dataclasses for entities (clean, type-safe, minimal boilerplate)"
  - "Pydantic v2 for YAML validation (strong typing, clear error messages)"
  - "Factory methods (from_data) for YAML→entity conversion"
  - "Registry pattern for centralized content lookup"
  - "Virtual environment for dependency isolation"

patterns-established:
  - "Entity factories: Entity.from_data(data_model) creates instances from YAML data"
  - "Registry lookup: registry.get_being(id) / registry.get_item(id)"
  - "Filtering: registry.get_beings_for_level(N) / registry.get_items_by_type(type)"
  - "Dice notation: DiceRoll.parse('NdM+B') for damage calculation"

# Metrics
duration: 6min
completed: 2026-02-08
---

# Phase 01 Plan 02: Entity Hierarchy & Data Pipeline Summary

**Entity hierarchy (Thing→Being→Player, Item) with YAML-driven data pipeline, 6 Phase 1 monsters, and 14 items with exact original DoomRL stats**

## Performance

- **Duration:** 6 min
- **Started:** 2026-02-08T12:48:50Z
- **Completed:** 2026-02-08T12:54:15Z
- **Tasks:** 2
- **Files modified:** 13

## Accomplishments
- Complete entity hierarchy with Thing base class, Being/Player/Item subclasses
- Pydantic validation models for YAML data
- Data registry with lookup and filtering capabilities
- 6 Phase 1 monsters (former, sergeant, imp, demon, cacodemon, lost_soul)
- 14 Phase 1 items (5 weapons, 2 armor, 4 ammo types, 2 health packs, 1 melee)
- Full YAML→Registry→Entity factory pipeline verified

## Task Commits

Each task was committed atomically:

1. **Task 1: Entity hierarchy (Thing, Being, Player, Item)** - `45f0e72` (feat)
2. **Task 2: Pydantic data models, YAML loader, registry, and content files** - `8d0087f` (feat)

## Files Created/Modified

### Entities
- `src/entities/thing.py` - Base Thing class with HP, armor, position, rendering
- `src/entities/being.py` - Being class with combat stats, inventory, AI, resistances
- `src/entities/player.py` - Player class with equipment, XP, statistics
- `src/entities/item.py` - Item class with weapon/armor properties, DiceRoll utility
- `src/entities/__init__.py` - Module exports

### Data Pipeline
- `src/data/models.py` - Pydantic models (BeingData, ItemData, NaturalWeaponData)
- `src/data/loader.py` - YAML loading functions
- `src/data/registry.py` - DataRegistry class for content lookup
- `src/data/__init__.py` - Module exports

### Content
- `data/beings.yaml` - 6 monsters with exact original stats
- `data/items.yaml` - 14 items with exact original stats

### Configuration
- `requirements.txt` - Python dependencies (pydantic, PyYAML, tcod, pygame)
- `.gitignore` - Python-specific patterns (venv/, __pycache__/, *.pyc)

## Decisions Made

**Virtual environment over system packages:** Created `venv/` for dependency isolation after encountering externally-managed-environment error. Clean separation between system Python and project dependencies.

**Pydantic v2 over v1:** Used modern Pydantic v2 syntax (`Field()`, `ConfigDict`, `populate_by_name`) for better typing and validation.

**Dataclasses for entities:** Lightweight, built-in, type-safe. Avoided ORM overhead since entities are runtime objects, not persisted.

**Factory pattern for YAML→Entity:** `Being.from_data(BeingData)` and `Item.from_data(ItemData)` cleanly separate data validation (Pydantic) from entity instantiation.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Created virtual environment and installed dependencies**
- **Found during:** Task 2 (attempting to import pydantic)
- **Issue:** Python 3.13 system requires virtual environment (externally-managed-environment), pydantic and PyYAML not available
- **Fix:** Created venv/, installed pydantic and PyYAML via pip in venv, updated .gitignore to exclude venv/
- **Files modified:** requirements.txt (created), .gitignore (added Python patterns)
- **Verification:** Pydantic imports successfully, YAML parsing works
- **Committed in:** 8d0087f (Task 2 commit)

---

**Total deviations:** 1 auto-fixed (1 blocking issue)
**Impact on plan:** Essential for task completion. Virtual environment is standard Python practice and required on modern systems. No scope creep.

## Issues Encountered

**Python 3.13 system restrictions:** System Python requires virtual environments (PEP 668). Resolved by creating venv/ and using `/home/olhasquew/doomrl/venv/bin/python3` for all subsequent commands.

**Forward reference type hints:** Used `TYPE_CHECKING` and string type hints (`'Item'`, `'BeingData'`) to avoid circular import issues between entities and data modules.

## User Setup Required

None - no external service configuration required.

**Developer setup:**
```bash
python3 -m venv venv
source venv/bin/activate  # or venv/bin/activate on Windows
pip install -r requirements.txt
```

## Next Phase Readiness

**Ready:**
- Entity hierarchy complete and tested
- Data pipeline validated and working
- 6 monsters and 14 items ready for use
- Factory pattern established for future content additions

**For future plans:**
- Combat system can use entity damage/armor properties
- AI system can use being speed/accuracy stats
- Inventory system can use item stackable/type properties
- Rendering system can use sprite_char/sprite_color
- Level generation can use registry.get_beings_for_level(N)

---

## Self-Check: PASSED

All files created, commits exist, data loads correctly:
- ✓ 10 files created as claimed
- ✓ 2 commits exist with correct hashes
- ✓ 6 beings load from YAML
- ✓ 14 items load from YAML
- ✓ Full registry→entity pipeline validated

---
*Phase: 01-foundation-core-loop*
*Completed: 2026-02-08*

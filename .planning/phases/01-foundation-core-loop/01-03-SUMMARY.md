---
phase: 01-foundation-core-loop
plan: 03
subsystem: map
tags: [tcod, numpy, bsp, fov, pathfinding, procedural-generation]

# Dependency graph
requires:
  - phase: 01-02
    provides: Entity hierarchy (Being, Item) and data registry
provides:
  - 2D map grid with Cell dataclass and CellFactory
  - FOV computation using tcod shadowcasting
  - A* pathfinding using tcod SimpleGraph
  - BSP procedural level generation with rooms and corridors
  - Console renderer with FOV-based visibility (bright/dimmed/black)
affects: [01-04, 01-05, 01-06, 01-07, 01-08]

# Tech tracking
tech-stack:
  added: [tcod.map, tcod.path, tcod.bsp, numpy]
  patterns: [CellFactory for YAML-driven cells, Level class with numpy arrays (order="F"), FOV-based rendering with dim_color]

key-files:
  created:
    - data/cells.yaml
    - src/map/cell.py
    - src/map/level.py
    - src/map/fov.py
    - src/map/pathfinding.py
    - src/map/generator.py
    - src/ui/renderer.py
  modified:
    - src/data/loader.py
    - src/data/registry.py
    - src/map/__init__.py
    - src/ui/__init__.py

key-decisions:
  - "Use tcod.constants.FOV_RESTRICTIVE for shadowcasting algorithm"
  - "Use tcod.path.SimpleGraph for pathfinding (cardinal=2, diagonal=3 costs)"
  - "Use numpy arrays with order='F' (column-major) for tcod compatibility"
  - "Use array[x, y] access pattern (tcod convention)"
  - "BSP settings: depth=5, min room 6x6, max ratio 1.5"
  - "5-12 monsters per level, 3-8 items per level"
  - "Dim explored tiles by halving RGB values"

patterns-established:
  - "CellFactory.initialize() loads cells.yaml and creates cell templates"
  - "Level.rebuild_arrays() syncs cell grid to numpy arrays after modifications"
  - "Level.update_fov() computes FOV and marks cells as explored"
  - "Renderer.dim_color() halves RGB for explored-but-not-visible tiles"
  - "BSP generates rooms, corridors, then populates with entities"

# Metrics
duration: 5min 34s
completed: 2026-02-08
---

# Phase 01 Plan 03: Map System Summary

**2D grid with BSP procedural generation, tcod FOV shadowcasting (radius 8), A* pathfinding, and console rendering with bright/dimmed/black visibility**

## Performance

- **Duration:** 5 min 34 sec
- **Started:** 2026-02-08T12:57:25Z
- **Completed:** 2026-02-08T13:02:59Z
- **Tasks:** 3
- **Files created:** 7
- **Files modified:** 4

## Accomplishments
- Map grid with Cell dataclass (walkable, transparent, explored, items list)
- FOV using tcod.map.compute_fov with FOV_RESTRICTIVE algorithm
- Pathfinding using tcod.path.SimpleGraph and Pathfinder (A*)
- BSP level generation with rooms and L-shaped corridors
- Console renderer with FOV-based visibility (bright for visible, dimmed for explored, black for unexplored)
- 5-12 monsters and 3-8 items placed per level based on dungeon depth

## Task Commits

Each task was committed atomically:

1. **Task 1: Map grid, cell types, FOV, and pathfinding** - `7a5c62f` (feat)
   - Created Cell dataclass and CellFactory
   - Created Level class with 2D grid and numpy arrays (order="F")
   - Added FOV wrapper using tcod.map.compute_fov
   - Added pathfinding wrapper using tcod.path.SimpleGraph
   - Added cells.yaml with floor, wall, door, stairs definitions
   - Updated DataRegistry to load cells and initialize CellFactory

2. **Task 2: Console renderer** - `b54ab00` (feat)
   - Created Renderer class for tcod console drawing
   - render_map with bright/dimmed/black rendering based on FOV and explored
   - render_beings and render_items for entities in FOV
   - dim_color method halves RGB values for explored tiles
   - render_all orchestrates map, items, beings (player last)

3. **Task 3: BSP level generation** - `253ebf5` (feat)
   - Created Room class for rectangular rooms
   - generate_level using tcod.bsp.BSP for Binary Space Partitioning
   - BSP depth 5, min room 6x6, max ratio 1.5
   - Rooms connected with L-shaped corridors (random direction order)
   - Player start in first room, stairs_down in last room
   - 5-12 monsters from registry.get_beings_for_level()
   - 3-8 items from registry.get_items_by_type()

**Plan metadata:** (will be committed separately with STATE.md)

## Files Created/Modified

**Created:**
- `data/cells.yaml` - Cell type definitions (floor, wall, doors, stairs) with chars, colors, walkable, transparent
- `src/map/cell.py` - Cell dataclass and CellFactory for creating cells from YAML
- `src/map/level.py` - Level class with 2D grid, numpy arrays, beings, items, FOV state
- `src/map/fov.py` - FOV computation wrapper using tcod.map.compute_fov
- `src/map/pathfinding.py` - Pathfinding wrapper using tcod.path.SimpleGraph and Pathfinder
- `src/map/generator.py` - BSP procedural level generation with Room class
- `src/ui/renderer.py` - Console renderer with FOV-based visibility rendering

**Modified:**
- `src/data/loader.py` - Added load_cells() to initialize CellFactory from cells.yaml
- `src/data/registry.py` - Load cells.yaml on DataRegistry.load_all()
- `src/map/__init__.py` - Export Cell, CellFactory, Level, compute_fov, find_path
- `src/ui/__init__.py` - Export Renderer

## Decisions Made

**tcod API choices:**
- Used `tcod.constants.FOV_RESTRICTIVE` for shadowcasting (had to import from tcod.constants, not tcod.map)
- Used `tcod.path.SimpleGraph` for pathfinding (requires cost array and cardinal/diagonal weights)
- Pathfinder needs SimpleGraph, not raw numpy array

**Array conventions:**
- Used `order="F"` (Fortran/column-major) for numpy arrays (tcod requirement)
- Used `array[x, y]` access pattern (tcod convention, not [row, col])

**BSP parameters:**
- Depth 5 for BSP splits (creates ~16-32 rooms)
- Min room size 6x6 (ensures rooms are playable)
- Max aspect ratio 1.5 (prevents extremely narrow rooms)
- L-shaped corridors with random direction order (horizontal-then-vertical or vertical-then-horizontal)

**Spawn counts:**
- 5-12 monsters per level (randomized for variety)
- 3-8 items per level (randomized)
- Monsters skip first room (where player starts)

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Fixed tcod.map.FOV_RESTRICTIVE import path**
- **Found during:** Task 1 (FOV implementation)
- **Issue:** `tcod.map.FOV_RESTRICTIVE` AttributeError - constant doesn't exist in tcod.map module
- **Fix:** Changed to `tcod.constants.FOV_RESTRICTIVE` after checking available constants
- **Files modified:** src/map/fov.py
- **Verification:** FOV computation succeeded, returned correct shape and visibility
- **Committed in:** 7a5c62f (Task 1 commit)

**2. [Rule 3 - Blocking] Fixed tcod.path.Pathfinder API usage**
- **Found during:** Task 1 (pathfinding verification)
- **Issue:** Pathfinder expects SimpleGraph, not raw numpy array (AttributeError: 'numpy.ndarray' object has no attribute '_order')
- **Fix:** Created SimpleGraph with cost array and cardinal/diagonal weights, then passed to Pathfinder
- **Files modified:** src/map/pathfinding.py
- **Verification:** Pathfinding found route successfully
- **Committed in:** 7a5c62f (Task 1 commit)

**3. [Rule 1 - Bug] Fixed Being.from_data() call signature**
- **Found during:** Task 3 (BSP generation verification)
- **Issue:** Called `Being.from_data(being_data, registry)` but signature is `from_data(data: BeingData)` - only takes data, not registry
- **Fix:** Removed registry argument from Being.from_data() call
- **Files modified:** src/map/generator.py
- **Verification:** Level generation succeeded with 6 monsters placed
- **Committed in:** 253ebf5 (Task 3 commit)

---

**Total deviations:** 3 auto-fixed (2 blocking API issues, 1 signature bug)
**Impact on plan:** All deviations were necessary to correct API usage. No scope creep. tcod API required checking documentation for correct import paths and graph creation.

## Issues Encountered

**tcod API learning curve:**
- tcod constants are in `tcod.constants`, not submodules
- tcod pathfinding requires SimpleGraph wrapper, not raw arrays
- tcod arrays must use order="F" (column-major) for compatibility

All issues resolved by checking tcod API documentation and adjusting code.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

**Ready for next phase:**
- Map system fully functional with FOV, pathfinding, and rendering
- BSP generates playable levels with rooms, corridors, monsters, items
- Renderer draws everything with proper FOV-based visibility
- Level tracks beings, items, stairs positions

**For phase 01-04 (Input Handling & Movement):**
- Level.is_walkable() checks both terrain and beings
- Level.get_being_at() for combat checks
- Level.visible array for FOV queries
- Player.x, Player.y will integrate with Level.add_being()

**For phase 01-05 (Combat System):**
- Level.beings list for target selection
- Level.visible for line-of-sight checks
- Level.remove_being() for death handling

**No blockers.** Map system is complete and tested.

---
*Phase: 01-foundation-core-loop*
*Completed: 2026-02-08*

## Self-Check: PASSED

All created files exist:
- data/cells.yaml
- src/map/cell.py
- src/map/level.py
- src/map/fov.py
- src/map/pathfinding.py
- src/map/generator.py
- src/ui/renderer.py

All commits exist:
- 7a5c62f (Task 1: map grid, FOV, pathfinding)
- b54ab00 (Task 2: console renderer)
- 253ebf5 (Task 3: BSP level generation)

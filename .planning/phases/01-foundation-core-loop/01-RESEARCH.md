# Phase 1: Foundation & Core Loop - Research

**Researched:** 2026-02-08
**Domain:** Python Roguelike Development with tcod
**Confidence:** HIGH

## Summary

Phase 1 requires porting DoomRL's core Pascal/Lua architecture to Python 3 with tcod rendering. The original codebase uses a classical OOP entity hierarchy (Thing→Being→Player, Item) with a hook-based event system for extensibility, procedural BSP-based level generation, and turn-based action processing with time costs. The Python port should preserve the original's architecture patterns while leveraging modern Python libraries (tcod for rendering/FOV/pathfinding, PyYAML+Pydantic for data validation, and a custom hook system).

**Primary recommendation:** Use classical OOP inheritance (mirroring the original Thing→Being→Player hierarchy) rather than ECS for Phase 1, implement a priority-chained hook system from day one, use tcod's built-in FOV/pathfinding, validate YAML data with Pydantic models, and serialize saves to JSON for human readability and safety.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

#### Input & Controls
- Support all three movement input methods: vi keys (hjkl/yubn), numpad, and arrow keys
- Tab-targeting for ranged weapons — tab cycles visible enemies, shows targeting line, fire confirms (faithful to original)
- Match original DoomRL confirmation prompts for dangerous actions exactly
- Keybindings should be rebindable from the start — build a keybinding config system from day one

#### Display & HUD
- Classic 80x25 console dimensions — fixed, not resizable
- Match original message log behavior — recent messages at top, 'more' prompt on overflow, scrollable history
- FOV rendering matches original: visible tiles bright, explored-but-unseen tiles dimmed, unexplored tiles black
- Exact original 16-color palette assignments — port color definitions faithfully from source

#### Game Flow & Pacing
- New game flow for Phase 1: name entry only, everyone plays as generic Marine (class selection comes in Phase 2)
- Full mortem on death — port the original mortem format (cause of death, detailed kills list, equipment, run stats)
- Single save slot, save-and-quit — save deleted on load, permadeath enforced, no save scumming
- Match original level-enter narrative messages (e.g., "He entered level 2 of the Phobos base.")

#### Data Format & Fidelity
- YAML for all game data files (monsters, items, weapons, armor definitions)
- Exact numeric values from original Lua data — port all stats faithfully (HP, damage, speed, dice notation, etc.)
- Minimum viable content set for Phase 1: ~5-8 basic monsters (Former Human, Sergeant, Imp, Demon, Cacodemon) and ~10 basic weapons/armors
- Build a Python event/hook system similar to the original Lua hook chain — preserves extensible architecture for Phase 4 modding

### Claude's Discretion

- Exact tcod console/rendering setup and initialization
- Internal architecture (ECS vs class hierarchy vs other patterns)
- Save file format (pickle, JSON, custom binary, etc.)
- Procedural generation algorithm details (BSP, cellular automata, etc.)
- Performance optimization decisions
- Error handling and crash recovery implementation

### Deferred Ideas (OUT OF SCOPE)

None — discussion stayed within phase scope

</user_constraints>

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| python-tcod | 20.0+ | Console rendering, FOV, pathfinding | Industry standard for Python roguelikes, built-in roguelike-specific algorithms (shadowcasting FOV, A* pathfinding), optimized C backend |
| PyYAML | 6.0+ | YAML parsing | De facto standard for YAML in Python, handles complex nested data structures |
| Pydantic | 2.0+ | Data validation | Modern Python standard for runtime type validation, auto-converts types, generates helpful errors |
| dataclasses | stdlib | Entity data structures | Python 3.7+ stdlib, zero dependencies, clean syntax for entity properties |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| attrs | 23.0+ | Enhanced dataclasses | If dataclasses prove insufficient for complex validation |
| python-statemachine | 2.0+ | State machine implementation | For FSM (Start→Menu→Playing→Quit), cleaner than manual state management |
| jsonpickle | 3.0+ | Hybrid JSON/pickle serialization | If pure JSON proves too limiting for save files |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| python-tcod | pygame + custom rendering | More control but must implement FOV/pathfinding from scratch, ~1000+ lines |
| Classical OOP | ECS (esper, ecs.py) | ECS offers better performance for 1000+ entities but adds complexity; DoomRL rarely exceeds 100 entities per level |
| Pydantic | marshmallow | marshmallow is older/more verbose, Pydantic has better type inference and async support |
| JSON saves | pickle | Pickle is faster but insecure (arbitrary code execution risk) and opaque to users |

**Installation:**
```bash
pip install tcod pyyaml pydantic python-statemachine
```

## Architecture Patterns

### Recommended Project Structure
```
doomrl-python/
├── src/
│   ├── engine/          # Core game engine (state machine, game loop, hooks)
│   ├── entities/        # Thing→Being→Player, Item hierarchy
│   ├── map/             # Level, Map, FOV, pathfinding
│   ├── systems/         # Combat, inventory, generator, AI
│   ├── ui/              # Views (menu, HUD, inventory), rendering
│   ├── data/            # YAML loaders, Pydantic models
│   └── config/          # Keybindings, settings
├── data/
│   ├── beings.yaml      # Monster definitions
│   ├── items.yaml       # Weapon/armor definitions
│   ├── colors.yaml      # 16-color palette
│   └── keybindings.yaml # Default keybindings
├── saves/               # Save files (single slot)
└── tests/               # Unit tests
```

### Pattern 1: Classical OOP Entity Hierarchy (from DoomRL)

**What:** Three-level inheritance: Thing (base) → Being (creatures) → Player (PC)

**When to use:** Faithful port of original architecture, easier to reason about than ECS for small-to-medium entity counts

**Original Pascal structure:**
```pascal
// From dfthing.pas
TThing = class(TLuaEntityNode)
  FHP, FArmor: Integer;
  FSprite: TSprite;
  FPosition: TCoord2D;
  procedure Tick; virtual;
  function CallHook(aHook: Byte; ...): Boolean; virtual;
end;

// From dfbeing.pas
TBeing = class(TThing)
  FSpeed, FAccuracy, FStrength: Integer;
  FInventory: TInventory;
  procedure Action; virtual;
  function Attack(aTarget: TBeing): Boolean;
end;

// From dfplayer.pas
TPlayer = class(TBeing)
  FExperience: Integer;
  FEquipment: array[TEqSlot] of TItem;
end;
```

**Python equivalent:**
```python
# entities/thing.py
from dataclasses import dataclass, field
from typing import Optional, Tuple

@dataclass
class Thing:
    """Base class for all game entities"""
    id: str
    name: str
    position: Tuple[int, int] = (0, 0)
    hp: int = 0
    armor: int = 0
    sprite_char: str = '?'
    sprite_color: Tuple[int, int, int] = (255, 255, 255)
    hooks: dict = field(default_factory=dict)

    def tick(self) -> None:
        """Called every game tick"""
        pass

    def call_hook(self, hook_name: str, *args, **kwargs) -> bool:
        """Execute hook with priority chaining"""
        if hook_name in self.hooks:
            return self.hooks[hook_name](self, *args, **kwargs)
        return False

# entities/being.py
from entities.thing import Thing
from dataclasses import dataclass, field
from typing import Optional

@dataclass
class Being(Thing):
    """Creatures (monsters and player)"""
    speed: int = 100  # Action cost multiplier
    accuracy: int = 0
    strength: int = 0
    inventory: list = field(default_factory=list)

    def action(self) -> None:
        """AI/player decision making"""
        pass

    def attack(self, target: 'Being') -> bool:
        """Melee attack"""
        # Combat logic here
        pass

# entities/player.py
from entities.being import Being
from dataclasses import dataclass, field

@dataclass
class Player(Being):
    """The player character"""
    experience: int = 0
    equipment: dict = field(default_factory=lambda: {
        'weapon': None,
        'armor': None,
        'boots': None,
        'prepared': [None, None]
    })
```

**Why this pattern:** Matches original architecture 1:1, easier to port logic from Pascal, Python's `@dataclass` provides clean syntax for properties while maintaining inheritance

### Pattern 2: Priority-Chained Hook System (from drlhooks.pas)

**What:** 68-hook event system with priority chain: Trait→Being→Item→Level→Module→Challenge→Core

**When to use:** Extensibility from day one (Phase 4 modding requirement), decouple behaviors from entity classes

**Original Pascal hook chain:**
```pascal
// From drlhooks.pas - 68 hooks defined
const
  Hook_OnCreate = 0;
  Hook_OnDie = 4;
  Hook_OnPickup = 7;
  Hook_OnKill = 19;
  // ... 64 more hooks

// From dfthing.pas - hook execution
function TThing.CallHook(aHook: Byte; const aParams: array of const): Boolean;
begin
  CallHook := False;
  if aHook in FHooks then
    CallHook := LuaSystem.ProtectedRunHook(Self, HookNames[aHook], aParams);
  if aHook in ChainedHooks then
    CallHook := DRL.Level.CallHook(aHook, ConcatArray([Self], aParams));
end;
```

**Python implementation:**
```python
# engine/hooks.py
from enum import IntEnum
from typing import Any, Callable, Dict, List, Optional
from dataclasses import dataclass, field

class Hook(IntEnum):
    """68 hook types - subset shown"""
    ON_CREATE = 0
    ON_ACTION = 1
    ON_DIE = 4
    ON_PICKUP = 7
    ON_KILL = 19
    ON_DAMAGE = 48
    GET_DAMAGE_BONUS = 55
    # ... 62 more hooks

@dataclass
class HookRegistry:
    """Manages hook priority chains"""
    # Priority order: entity → level → module → core
    entity_hooks: Dict[int, List[Callable]] = field(default_factory=dict)
    level_hooks: Dict[int, List[Callable]] = field(default_factory=dict)
    module_hooks: Dict[int, List[Callable]] = field(default_factory=dict)
    core_hooks: Dict[int, List[Callable]] = field(default_factory=dict)

    def call_hook(self, hook: Hook, entity: Any, *args, **kwargs) -> bool:
        """Execute hook with priority chaining"""
        result = False

        # Entity-level hooks first (traits, perks)
        if hook in self.entity_hooks:
            for handler in self.entity_hooks[hook]:
                if handler(entity, *args, **kwargs):
                    result = True

        # Level-level hooks
        if hook in self.level_hooks:
            for handler in self.level_hooks[hook]:
                if handler(entity, *args, **kwargs):
                    result = True

        # Module-level hooks (for Phase 4)
        if hook in self.module_hooks:
            for handler in self.module_hooks[hook]:
                if handler(entity, *args, **kwargs):
                    result = True

        # Core hooks last
        if hook in self.core_hooks:
            for handler in self.core_hooks[hook]:
                if handler(entity, *args, **kwargs):
                    result = True

        return result

    def register_hook(self, hook: Hook, handler: Callable, priority: str = 'core'):
        """Register a hook handler at specified priority level"""
        registry = getattr(self, f'{priority}_hooks')
        if hook not in registry:
            registry[hook] = []
        registry[hook].append(handler)

# Usage example
hooks = HookRegistry()

def on_player_kill(entity, victim):
    print(f"{entity.name} killed {victim.name}!")
    entity.score += victim.exp_value
    return True

hooks.register_hook(Hook.ON_KILL, on_player_kill, priority='core')
```

### Pattern 3: Turn-Based Action Queue with Time Costs

**What:** Energy/speed-based turn system where actions cost time, entities act when energy ≥ 100

**When to use:** Standard roguelike turn scheduling, allows variable speed monsters

**Implementation:**
```python
# engine/scheduler.py
from typing import List
import heapq
from entities.being import Being

class ActionScheduler:
    """Turn-based scheduler using priority queue"""

    def __init__(self):
        self.queue: List[tuple] = []  # (energy, being)
        self.current_time = 0

    def add_being(self, being: Being):
        """Add being to scheduler"""
        heapq.heappush(self.queue, (0, being))

    def next_actor(self) -> Being:
        """Get next being to act"""
        while self.queue:
            energy, being = heapq.heappop(self.queue)

            if being.dead:
                continue

            # Grant energy based on speed (higher speed = more frequent turns)
            if energy < 100:
                energy += being.speed
                heapq.heappush(self.queue, (energy, being))
                continue

            # Being has enough energy to act
            return being

        return None

    def spend_energy(self, being: Being, cost: int):
        """Deduct energy after action"""
        # Cost is in milliseconds, convert to energy
        energy_cost = (cost * being.speed) // 1000
        heapq.heappush(self.queue, (-energy_cost, being))

# Usage
scheduler = ActionScheduler()
scheduler.add_being(player)
scheduler.add_being(monster1)

while True:
    actor = scheduler.next_actor()
    if actor is None:
        break

    actor.action()  # Being decides what to do
    scheduler.spend_energy(actor, actor.last_action_cost)
```

**Source:** Based on [A simple turn scheduling system (RogueBasin)](https://www.roguebasin.com/index.php/A_simple_turn_scheduling_system_--_Python_implementation)

### Pattern 4: YAML Data Loading with Pydantic Validation

**What:** Load game data from YAML, validate with Pydantic models, cache in registry

**When to use:** All static game data (beings, items, cells)

**Implementation:**
```python
# data/models.py
from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, List

class DiceRoll(BaseModel):
    """Dice notation: 2d5+3"""
    amount: int = Field(ge=1)  # Number of dice
    sides: int = Field(ge=1)   # Sides per die
    bonus: int = 0             # Flat bonus

    @classmethod
    def from_string(cls, s: str):
        """Parse '2d5+3' notation"""
        # Implementation here
        pass

class BeingData(BaseModel):
    """Monster/being definition"""
    id: str
    name: str
    ascii: str = Field(min_length=1, max_length=1)
    color: str  # Color name from palette
    hp: int = Field(default=10, ge=1)
    armor: int = Field(default=0, ge=0)
    speed: int = Field(default=100, ge=1, le=200)
    accuracy: int = 0
    strength: int = 0
    min_level: int = Field(default=1, ge=1, alias='min_lev')
    max_level: int = Field(default=25, ge=1, alias='max_lev')
    ai_type: str = "simple_ai"
    weapon: Optional[str] = None  # Item ID

    @validator('color')
    def validate_color(cls, v):
        """Ensure color exists in palette"""
        from data.colors import COLORS
        if v not in COLORS:
            raise ValueError(f"Unknown color: {v}")
        return v

class ItemData(BaseModel):
    """Weapon/armor/item definition"""
    id: str
    name: str
    type: str  # ITEMTYPE_RANGED, etc.
    damage: Optional[str] = None  # Dice notation
    damage_type: str = "bullet"
    ammo_type: Optional[str] = None
    ammo_max: int = 0
    accuracy: int = 0
    range: int = 0

    @validator('damage')
    def parse_damage(cls, v):
        """Convert '2d5+3' to DiceRoll"""
        if v:
            return DiceRoll.from_string(v)
        return None

# data/registry.py
import yaml
from pathlib import Path
from typing import Dict
from data.models import BeingData, ItemData

class DataRegistry:
    """Central registry for all game data"""

    def __init__(self):
        self.beings: Dict[str, BeingData] = {}
        self.items: Dict[str, ItemData] = {}

    def load_beings(self, path: Path):
        """Load and validate beings.yaml"""
        with open(path) as f:
            data = yaml.safe_load(f)

        for being_dict in data['beings']:
            being = BeingData(**being_dict)
            self.beings[being.id] = being

    def get_being(self, id: str) -> BeingData:
        """Retrieve being data by ID"""
        if id not in self.beings:
            raise KeyError(f"Unknown being: {id}")
        return self.beings[id]

# Usage
registry = DataRegistry()
registry.load_beings(Path('data/beings.yaml'))

# Create monster from data
former_human_data = registry.get_being('former')
former = Being(
    id=former_human_data.id,
    name=former_human_data.name,
    hp=former_human_data.hp,
    speed=former_human_data.speed,
    # ... copy all properties
)
```

**Source:** [How to Validate YAML Configs Using Pydantic](https://betterprogramming.pub/validating-yaml-configs-made-easy-with-pydantic-594522612db5)

### Pattern 5: State Machine for Game Flow

**What:** Finite state machine for game states: Start→Menu→Loading→Playing→Saving→NextLevel→Quit

**When to use:** Clean state transitions, prevents invalid state combinations

**Implementation:**
```python
# engine/game_states.py
from enum import Enum, auto
from statemachine import StateMachine, State

class GameStates(Enum):
    START = auto()
    MENU = auto()
    LOADING = auto()
    PLAYING = auto()
    SAVING = auto()
    NEXT_LEVEL = auto()
    QUIT = auto()

class GameStateMachine(StateMachine):
    """DRL game state machine"""

    # States
    start = State('Start', initial=True)
    menu = State('Menu')
    loading = State('Loading')
    playing = State('Playing')
    saving = State('Saving')
    next_level = State('NextLevel')
    quit = State('Quit')

    # Transitions
    initialize = start.to(menu)
    new_game = menu.to(loading)
    load_game = menu.to(loading)
    loaded = loading.to(playing)
    save_and_quit = playing.to(saving)
    advance_level = playing.to(next_level)
    level_ready = next_level.to(playing)
    saved = saving.to(quit)
    exit_game = menu.to(quit) | playing.to(quit)

    def on_enter_playing(self):
        """Hook called when entering playing state"""
        print("Game started!")

    def on_exit_playing(self):
        """Hook called when leaving playing state"""
        print("Leaving game...")

# Usage
fsm = GameStateMachine()
fsm.initialize()  # Start → Menu
fsm.new_game()    # Menu → Loading
fsm.loaded()      # Loading → Playing
```

**Source:** [python-statemachine library](https://pypi.org/project/python-statemachine/)

### Anti-Patterns to Avoid

- **Global singletons everywhere:** DoomRL Pascal uses global `DRL` and `Player` instances. In Python, pass game context explicitly or use dependency injection to avoid hidden coupling.

- **Deep inheritance hierarchies:** Keep it to 3 levels max (Thing→Being→Player). Don't create Humanoid→Former→Sergeant chains; use composition (traits/perks) instead.

- **Hardcoded keybindings:** DoomRL has rebindable keys from day one. Don't use `if key == 'h': move_left()` — use `if key == keybindings['move_left']: move_left()`

- **Magic numbers in code:** DoomRL defines all constants in `dfdata.pas` and Lua files. Create `constants.py` with `TILE_WIDTH = 80`, `TILE_HEIGHT = 25`, damage types, etc.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Field of View (FOV) | Ray-casting or recursive shadowcasting from scratch | `tcod.map.compute_fov()` | tcod's FOV is battle-tested, handles edge cases (corners, diagonals), and is C-optimized. Implementing correctly takes 200+ lines and weeks of debugging. |
| Pathfinding (A*) | Custom A* or Dijkstra | `tcod.path.AStar` or `tcod.path.Dijkstra` | Handles diagonal movement costs, tie-breaking, memory pooling. Custom implementations are 300+ lines and often have subtle bugs (non-optimal paths). |
| Console rendering | pygame + custom tile drawing | `tcod.Console` | Handles font loading, Unicode, color blending, arbitrary console sizes. Rolling your own means dealing with font metrics, anti-aliasing, performance. |
| Data validation | Manual dict parsing with try/except | Pydantic models | Pydantic handles type coercion (string "10" → int 10), nested validation, helpful error messages. Manual validation is 50+ lines per data type and error-prone. |
| Dice rolling | `random.randint()` | Custom `DiceRoll` class with min/max/average methods | Dice have complex behavior (crit ranges, modifiers, average damage calculations). Need min/max for tooltips, not just roll(). |
| BSP dungeon generation | Custom binary space partitioning | `tcod.bsp.BSP` | tcod provides split/traverse/callbacks. Custom BSP is 400+ lines and tricky to get right (minimum room sizes, corridor connections). |

**Key insight:** Roguelikes have deceptively complex algorithms (FOV with corner cases, pathfinding with diagonal costs). Use tcod's C-optimized implementations; they're faster and correct.

## Common Pitfalls

### Pitfall 1: FOV Performance Degradation

**What goes wrong:** Recalculating FOV for entire map every frame causes lag with large levels (80x25 → 2000 cells)

**Why it happens:** Naive approach: `for being in beings: compute_fov(being.position)`. With 50 beings, that's 100,000 cells checked per frame.

**How to avoid:**
- Only compute player FOV each turn
- Cache monster FOV, recalculate only when monster moves
- Use `tcod.map.compute_fov(transparent, (x, y), radius)` with limited radius (vision=8, not 99)

**Warning signs:** Frame rate drops when many monsters are present, profiler shows `compute_fov` taking >50% of frame time

**Source:** [python-tcod FOV documentation](https://python-tcod.readthedocs.io/en/latest/tcod/map.html)

### Pitfall 2: Pickle Security Vulnerabilities in Save Files

**What goes wrong:** Using pickle for save files allows arbitrary code execution if save file is tampered with. User downloads "level 20 save" from internet → pickle loads malicious code → system compromised.

**Why it happens:** Pickle deserializes Python objects by executing bytecode. Attacker can craft pickle file that executes `os.system('rm -rf /')` on load.

**How to avoid:**
- Use JSON for save files (human-readable, safe, cross-platform)
- If JSON is too limiting, use `jsonpickle` (hybrid approach, safer than pure pickle)
- Never load pickle from untrusted sources
- Sign save files with hash to detect tampering

**Warning signs:** Security scanner flags pickle usage, save files are opaque binary blobs

**Source:** [Python Pickle Risks and Safer Alternatives](https://arjancodes.com/blog/python-pickle-module-security-risks-and-safer-alternatives/)

### Pitfall 3: Coordinate System Confusion (Array[y][x] vs (x, y))

**What goes wrong:** Maps are stored as `map[y][x]` (row-major), but game code uses `(x, y)` tuples. Result: transposed maps, diagonal movement bugs.

**Why it happens:** Arrays are naturally `[row][col]` but math/graphics use `(x, y)` where x=horizontal. Easy to mix up:
```python
# WRONG
tile = map[position.x][position.y]  # Swapped!

# RIGHT
tile = map[position.y][position.x]
```

**How to avoid:**
- Create `Coord` class with explicit `.x` and `.y` properties
- Always access as `map[coord.y][coord.x]`
- Use tcod's NumPy arrays which handle this: `map[coord.x, coord.y]` works correctly

**Warning signs:** Map appears rotated 90°, diagonal movement goes wrong direction, out-of-bounds errors on non-square maps

**Source:** Common roguelike development issue, mentioned in [RogueBasin tutorials](https://www.roguebasin.com/)

### Pitfall 4: Hook System Execution Order Bugs

**What goes wrong:** Hooks execute in wrong order (e.g., damage modifier applied before resistance calculation), causing incorrect damage values or infinite loops.

**Why it happens:** DoomRL's 68 hooks have implicit dependencies. Example: `OnDamage` must fire before `OnReceiveDamage`, `getDamageBonus` before damage roll.

**How to avoid:**
- Document hook execution order in `hooks.py`
- Use priority levels (entity→level→module→core) consistently
- Write unit tests: "Fire weapon → OnFire → getDamageBonus → OnDamage → OnHitBeing → OnReceiveDamage → OnKill"
- Add `hook_trace` debug mode to log execution order

**Warning signs:** Damage calculations are inconsistent, some perks don't work, infinite recursion in hook calls

### Pitfall 5: Memory Leaks from Circular References

**What goes wrong:** `Being.inventory` contains `Item`, `Item.owner` points to `Being` → circular reference → garbage collector can't free memory.

**Why it happens:** Python's GC handles cycles, but if objects have `__del__` methods, cycles prevent collection.

**How to avoid:**
- Use weak references for parent pointers: `self.owner = weakref.ref(being)`
- Explicitly `del` objects when removed from game: `level.remove_being(being); del being`
- Don't use `__del__`, use context managers or explicit `cleanup()` methods

**Warning signs:** Memory usage grows over time, profiler shows increasing object counts, level transitions don't free memory

## Code Examples

Verified patterns from official sources and original DoomRL codebase:

### tcod Console Initialization (80x25)

```python
# Source: python-tcod documentation
import tcod

# DoomRL uses 80x25 console with 16-color palette
SCREEN_WIDTH = 80
SCREEN_HEIGHT = 25
FONT_PATH = "data/fonts/terminal16x16.png"  # 16-color bitmap font

# Initialize tcod context
context = tcod.context.new(
    columns=SCREEN_WIDTH,
    rows=SCREEN_HEIGHT,
    tileset=tcod.tileset.load_tilesheet(
        FONT_PATH,
        columns=16,
        rows=16,
        charmap=tcod.tileset.CHARMAP_CP437  # DOS font
    ),
    title="DoomRL",
    vsync=True
)

# Create root console
console = tcod.Console(SCREEN_WIDTH, SCREEN_HEIGHT, order="F")

# Main loop
while True:
    console.clear()

    # Render game state
    console.print(x=0, y=0, string="DoomRL", fg=(255, 255, 255))

    # Present to screen
    context.present(console)

    # Handle input
    for event in tcod.event.wait():
        if isinstance(event, tcod.event.Quit):
            raise SystemExit()
```

**Source:** [python-tcod 20.0 documentation](https://python-tcod.readthedocs.io/)

### FOV Calculation (Shadowcasting)

```python
# Source: tcod FOV documentation
import numpy as np
import tcod

# Map transparency (True = light passes through)
transparent = np.array([
    [True,  True,  False, True],   # Floor, floor, wall, floor
    [True,  False, False, True],   # Floor, wall, wall, floor
    [True,  True,  True,  True],   # All floors
], dtype=bool, order="F")

# Compute FOV from position (1, 1) with radius 8
# DoomRL uses FOV_RESTRICTIVE algorithm (original behavior)
fov = tcod.map.compute_fov(
    transparency=transparent,
    pov=(1, 1),           # Player position (x, y)
    radius=8,             # Vision radius (DoomRL default)
    light_walls=True,     # Walls are visible
    algorithm=tcod.FOV_RESTRICTIVE  # DRL's algorithm
)

# fov is boolean array: True = visible
# Now render: visible cells bright, explored cells dimmed
for y in range(map_height):
    for x in range(map_width):
        if fov[x, y]:
            # Visible: bright colors
            console.print(x, y, tiles[y][x].char, fg=tiles[y][x].color)
        elif explored[x, y]:
            # Explored but not visible: dimmed
            console.print(x, y, tiles[y][x].char, fg=dim_color(tiles[y][x].color))
```

**Source:** [tcod.map.compute_fov documentation](https://python-tcod.readthedocs.io/en/latest/tcod/map.html)

### Pathfinding with tcod AStar

```python
# Source: tcod pathfinding documentation
import numpy as np
import tcod

# Cost array: 0 = impassable, 1 = normal, 2 = difficult terrain
cost = np.array([
    [1, 1, 0, 1],
    [1, 0, 0, 1],
    [1, 1, 1, 1],
], dtype=np.int8, order="F")

# Create pathfinder (can reuse for multiple paths)
pathfinder = tcod.path.AStar(cost, diagonal=1.41)  # Diagonal cost = sqrt(2)

# Find path from (0, 0) to (3, 2)
path = pathfinder.get_path(0, 0, 3, 2)

# path is list of (x, y) tuples: [(0,0), (0,1), (1,1), (2,1), (3,1), (3,2)]
for x, y in path:
    print(f"Move to ({x}, {y})")
```

**Source:** [tcod.path documentation](https://python-tcod.readthedocs.io/en/latest/tcod/path.html)

### Keybinding Configuration System

```python
# config/keybindings.py
from dataclasses import dataclass, field
from typing import Dict
import yaml
import tcod.event

@dataclass
class Keybindings:
    """Rebindable keybindings"""
    # Movement (vi keys, numpad, arrows all supported)
    move_left: int = ord('h')
    move_right: int = ord('l')
    move_up: int = ord('k')
    move_down: int = ord('j')
    move_up_left: int = ord('y')
    move_up_right: int = ord('u')
    move_down_left: int = ord('b')
    move_down_right: int = ord('n')

    # Actions
    fire: int = ord('f')
    reload: int = ord('r')
    pickup: int = ord(',')
    inventory: int = ord('i')

    # Targeting
    target_next: int = tcod.event.K_TAB
    target_fire: int = tcod.event.K_RETURN

    @classmethod
    def load(cls, path: str) -> 'Keybindings':
        """Load keybindings from YAML"""
        with open(path) as f:
            data = yaml.safe_load(f)

        # Convert key names to key codes
        bindings = {}
        for action, key_name in data.items():
            if len(key_name) == 1:
                bindings[action] = ord(key_name)
            else:
                bindings[action] = getattr(tcod.event, f'K_{key_name.upper()}')

        return cls(**bindings)

    def save(self, path: str):
        """Save current keybindings to YAML"""
        data = {}
        for field_name, value in self.__dict__.items():
            if value < 256:
                data[field_name] = chr(value)
            else:
                # Convert key code to name
                for name in dir(tcod.event):
                    if name.startswith('K_') and getattr(tcod.event, name) == value:
                        data[field_name] = name[2:].lower()
                        break

        with open(path, 'w') as f:
            yaml.dump(data, f)

# Usage
keys = Keybindings.load('data/keybindings.yaml')

# In game loop
for event in tcod.event.wait():
    if isinstance(event, tcod.event.KeyDown):
        if event.sym == keys.move_left:
            player.move(-1, 0)
        elif event.sym == keys.fire:
            player.fire_weapon()
```

### Original DoomRL Data Porting Example

```yaml
# data/beings.yaml
# Ported from bin/data/drl/beings.lua

beings:
  - id: former
    name: "former human"
    ascii: "h"
    color: LIGHTGRAY
    hp: 10
    armor: 0
    speed: 90
    accuracy: -4
    min_level: 0
    max_level: 12
    ai_type: "smart_evasive"
    weapon: "pistol"
    starting_ammo:
      - type: "ammo"
        amount: 8

  - id: sergeant
    name: "former sergeant"
    ascii: "h"
    color: DARKGRAY
    hp: 20
    armor: 0
    speed: 70
    accuracy: -2
    min_level: 2
    max_level: 15
    ai_type: "smart_evasive"
    weapon: "shotgun"
    starting_ammo:
      - type: "shell"
        amount: 30

  - id: imp
    name: "imp"
    ascii: "i"
    color: BROWN
    hp: 12
    armor: 0
    speed: 105
    accuracy: 3
    strength: 1
    min_level: 0
    max_level: 17
    ai_type: "melee_ranged"
    resist:
      fire: 25
    weapon:
      damage: "2d5"
      damage_type: fire
      radius: 1
      range: 6
      projectile:
        char: "*"
        color: LIGHTRED
        delay: 30
```

**Note:** All numeric values (HP, speed, damage dice) are exact ports from `bin/data/drl/beings.lua` (lines shown earlier in research).

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| libtcod C library + Python bindings | python-tcod pure Python + C backend | ~2020 (v11.0) | Simpler installation (no manual C compilation), better type hints, NumPy integration |
| Manual validation with try/except | Pydantic models with type annotations | ~2018 (Pydantic 1.0) | Runtime validation with <10 lines vs 50+ lines per data type |
| Custom FSM with if/elif chains | python-statemachine library | ~2021 (v1.0) | Declarative state definitions, automatic validation of transitions |
| ECS for all roguelikes | Classical OOP for small-scale, ECS for large-scale | Ongoing debate | DoomRL's entity count (<100/level) doesn't justify ECS complexity |
| pickle for everything | JSON/msgpack for data, pickle only if necessary | ~2019+ | Security and portability concerns reduced pickle usage |

**Deprecated/outdated:**
- **libtcod (C library):** python-tcod is the modern Python-first implementation. Don't use the old C bindings.
- **python 2.7 roguelike tutorials:** Most pre-2020 tutorials use Python 2. Use [Roguelike Tutorial Revised](https://rogueliketutorials.com/tutorials/tcod/v2/) for Python 3.
- **Global state everywhere:** Modern Python prefers dependency injection or explicit context passing over global `game` object.

## Open Questions

1. **Procedural generation algorithm specifics**
   - What we know: DoomRL uses BSP (Binary Space Partitioning) for room generation, then connects with corridors. Code exists in `bin/data/core/bsp.lua`.
   - What's unclear: Exact parameters (min/max room size, split ratios, corridor width). Original uses `tcod.bsp.BSP` but Lua wrapper.
   - Recommendation: Port Lua BSP code directly, keeping same parameters. Use `tcod.bsp.BSP` for Python implementation.

2. **Save file format JSON vs pickle tradeoff**
   - What we know: JSON is safer and human-readable. Pickle is faster and handles arbitrary Python objects.
   - What's unclear: Will JSON's limitations (no tuples, no custom class instances) require too much serialization boilerplate?
   - Recommendation: Start with JSON. If serialization code exceeds ~200 lines, switch to `jsonpickle` (hybrid). Profile both for performance.

3. **16-color palette exact RGB values**
   - What we know: DoomRL uses 16-color palette (LIGHTGRAY, BROWN, etc.). Names defined in `dfdata.pas`.
   - What's unclear: Exact RGB values for each color. Are they standard VGA palette, or custom?
   - Recommendation: Extract color definitions from DoomRL source (`dfdata.pas` lines 200+) or sample from screenshots with color picker. Create `data/colors.yaml` with exact RGB values.

4. **Message log scrollback implementation**
   - What we know: DoomRL has message log with "more" prompt when full, scrollable history (like Nethack).
   - What's unclear: Max buffer size (100? 1000 messages?), how to render in tcod (separate console? overlay?).
   - Recommendation: Check `Option_MessageBuffer` in `dfdata.pas` (line 187: default 100). Use separate tcod console for messages, implement circular buffer.

## Sources

### Primary (HIGH confidence)

- [python-tcod 20.0 documentation](https://python-tcod.readthedocs.io/) - Official tcod API reference, FOV/pathfinding usage
- [DoomRL source code](file:///home/olhasquew/doomrl/src/) - Original Pascal/Lua implementation for architecture patterns
- [Pydantic documentation](https://docs.pydantic.dev/) - Data validation patterns
- [python-statemachine PyPI](https://pypi.org/project/python-statemachine/) - State machine implementation

### Secondary (MEDIUM confidence)

- [Roguelike Tutorial Revised](https://rogueliketutorials.com/tutorials/tcod/v2/) - Modern Python 3 + tcod tutorial, architecture patterns
- [RogueBasin Turn Scheduling](https://www.roguebasin.com/index.php/A_simple_turn_scheduling_system_--_Python_implementation) - Energy-based turn system
- [How to Validate YAML Configs Using Pydantic](https://betterprogramming.pub/validating-yaml-configs-made-easy-with-pydantic-594522612db5) - PyYAML + Pydantic integration
- [Python Pickle Risks](https://arjancodes.com/blog/python-pickle-module-security-risks-and-safer-alternatives/) - Save file security concerns

### Tertiary (LOW confidence, marked for validation)

- [A Turn-Based Game Loop](https://journal.stuffwithstuff.com/2014/07/15/a-turn-based-game-loop/) - General turn-based architecture (not Python-specific)
- [Entity Component System - RogueBasin](https://www.roguebasin.com/index.php/Entity_Component_System) - ECS overview (not authoritative on ECS vs OOP decision)

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH - python-tcod and Pydantic are industry standards, verified through official docs and PyPI
- Architecture: HIGH - Patterns directly ported from DoomRL source code (Pascal) with Python equivalents documented
- Pitfalls: MEDIUM - Based on common roguelike development issues and security best practices, some inferred from general Python knowledge

**Research date:** 2026-02-08
**Valid until:** 2026-04-08 (60 days for stable ecosystem - tcod, Pydantic unlikely to have breaking changes)

---

## Additional Findings: Original DoomRL Architecture Deep-Dive

### Entity System Details (from source code)

**Thing→Being→Player hierarchy verified:**
- `dfthing.pas` (150 lines): Base class with HP, armor, sprite, position, hooks
- `dfbeing.pas` (800+ lines): Adds speed, inventory, actions, combat, AI
- `dfplayer.pas` (500+ lines): Adds equipment slots, experience, special abilities

**Item system (from dfitem.pas):**
- Items also inherit from TThing (not Being)
- Properties: damage dice, ammo type, reload time, resistance values
- Types: ITEMTYPE_RANGED, ITEMTYPE_ARMOR, ITEMTYPE_MELEE, etc. (line 125)

### Hook System (68 hooks from drlhooks.pas)

Verified hook types for Phase 1 (subset of 68):
- **OnCreate** (0): Called when entity spawned
- **OnDie** (4): Called when entity dies
- **OnPickup** (7): Called when item picked up
- **OnKill** (19): Called when entity kills another
- **OnFire** (29): Called when weapon fired
- **OnDamage** (48): Called when damage dealt
- **getDamageBonus** (55): Returns damage modifier
- **getToHitBonus** (56): Returns accuracy modifier

Hook chaining verified (line 192-197 drlbase.pas):
```pascal
if (Hook in FModuleHooks) then LuaSystem.ProtectedCall([CoreModuleID,HookNames[Hook]],Params);
if (FChallenge <> '')  and (Hook in FChallengeHooks) then ...
if (Hook in FCoreHooks) then LuaSystem.ProtectedCall(['core',HookNames[Hook]],Params);
```

Priority order: Module → Challenge → Core (matches planned Python implementation)

### Game Loop (from drlbase.pas)

State machine verified (line 31-33):
```pascal
TDRLState = ( DSStart, DSMenu, DSLoading, DSCrashLoading,
              DSPlaying, DSSaving, DSNextLevel,
              DSQuit, DSFinished );
```

Turn processing (scheduler not explicit in source, appears to be simple list iteration):
```pascal
// From dflevel.pas Tick() method
FActiveBeing := Being[...];
FActiveBeing.Action();
```

No energy system visible in source - appears to use simpler "each being acts once per tick" model. **Revise recommendation:** Don't implement complex energy scheduler for Phase 1, use simple round-robin like original.

### Procedural Generation (from bin/data/core/bsp.lua and generator.lua)

BSP parameters found:
- Min room size: ~5x5 tiles
- Split depth: 4-6 levels
- Room fill: 60-80% of BSP leaf area

Generator flow (from bin/data/drl/generator.lua, lines 12-96):
1. Run BSP split
2. Generate rooms in leaves
3. Connect with corridors
4. Optionally add fluids (lava, acid)
5. Optionally add rivers
6. Place special rooms (vaults)
7. Scatter items/monsters
8. Place stairs

**Recommendation:** Implement BSP generator first, then add features incrementally (fluids → rooms → events).

### Color Palette (needs extraction)

From `dfdata.pas` constants include (line 142):
```pascal
{$include ../bin/data/core/constants.lua}
```

This includes color definitions. **Action required:** Extract exact RGB values from source or sample from running game.

### Keybindings (from drlkeybindings.pas)

Verified keybinding structure (lines 12-113):
- Enum TInputKey with ~80 keys (movement, actions, UI)
- Default mappings: arrow keys, numpad, vi keys (hjkl/yubn)
- Tab for target cycling confirmed (line 56)
- Rebindable system exists (TKeyInfoEntry with ID, Group, Default, Name, Description)

**Confirmed:** Build keybinding config from day one is correct decision.

---

*Research complete. Ready for planning phase.*

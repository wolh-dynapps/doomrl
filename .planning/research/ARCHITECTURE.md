# Architecture Patterns

**Domain:** Python Roguelike Game (DoomRL Port)
**Researched:** 2026-02-08
**Confidence:** MEDIUM (based on training data for Python roguelike patterns; web verification unavailable)

## Recommended Architecture

**Hybrid Entity-Component with Event Hooks**

Modern Python roguelikes typically use either pure ECS (Entity Component System) or a hybrid OOP-with-components approach. For DoomRL's port, **recommend hybrid OOP with event system** because:

1. DoomRL's existing 68+ hook architecture maps naturally to Python events/signals
2. Entity hierarchy (Thing→Being→Player, Item) is shallow enough that OOP works well
3. Component pattern handles variation (traits, perks, equipment affects) without deep inheritance
4. Easier to port incrementally from Pascal class structure

### High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                         Main Entry                           │
│  (main.py: arg parsing, state selection, restart loop)      │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                      Game Engine                             │
│  (engine.py: state machine, main loop, subsystem coord.)    │
│   States: START → MENU → LOADING → PLAYING → QUIT          │
└──┬───────────┬──────────┬───────────┬────────────┬─────────┘
   │           │          │           │            │
   ▼           ▼          ▼           ▼            ▼
┌──────┐  ┌────────┐  ┌──────┐  ┌─────────┐  ┌──────────┐
│Event │  │Entity  │  │Level │  │Content  │  │UI/View   │
│Hub   │  │System  │  │System│  │Loader   │  │Stack     │
└──────┘  └────────┘  └──────┘  └─────────┘  └──────────┘
   │          │          │           │            │
   │          │          │           │            │
   └──────────┴──────────┴───────────┴────────────┘
              Event Flow (hooks chain through layers)
```

### Component Boundaries

| Component | Responsibility | Communicates With |
|-----------|---------------|-------------------|
| **Engine** | State machine (START/MENU/LOADING/PLAYING/QUIT), main loop, coordinates all subsystems | All (orchestrator role) |
| **EventHub** | Registers/dispatches events, manages hook chains (Trait→Being→Item→Level→Module→Core) | All components (central nervous system) |
| **EntityManager** | Owns all entities (beings, items), handles creation/destruction, UID assignment | Engine, Level, EventHub |
| **Level** | Map grid, spatial queries, vision/FOV, pathfinding, turn processing | Engine, EntityManager, EventHub |
| **ContentLoader** | Loads YAML/JSON game data, validates schemas, provides prototype lookup | Engine (startup), EntityManager (creation) |
| **InputHandler** | Converts tcod events → game commands, manages keybindings, targeting mode | Engine, UI |
| **ActionSystem** | Processes commands → actions, validates, executes, costs time | Engine, EntityManager, Level |
| **UIStack** | Push/pop UI layers (menu, inventory, character sheet), renders to tcod console | Engine, InputHandler |
| **Renderer** | Draws map, entities, UI to tcod console; handles both ASCII and tiles | Level, EntityManager, UIStack |
| **SaveSystem** | Serializes/deserializes game state (pickle or JSON) | Engine, EntityManager, Level |
| **ModuleSystem** | Discovers/loads mods from directories, overrides content | ContentLoader, EventHub |

### Data Flow

#### Startup Flow
```
main.py
  → Engine.__init__()
    → ContentLoader.load_all() (core.yaml, drl.yaml)
      → ModuleSystem.discover_modules()
        → ContentLoader.apply_overrides()
    → EventHub.register_core_hooks()
    → Engine.state = START
```

#### Turn Flow (Playing State)
```
Engine.main_loop()
  → InputHandler.get_input() → Command
    → ActionSystem.validate(Command) → Action
      → EventHub.emit("pre_action", being, action)
        → [hook chain: Trait→Being→Item→Level→Module→Core]
      → Action.execute()
        → Level.update_spatial(entity, old_pos, new_pos)
        → EventHub.emit("post_action", being, action, result)
      → ActionSystem.charge_time(being, action.time_cost)
    → Level.process_turn() (NPCs act)
      → for npc in Level.active_beings:
          → AI.choose_action(npc) → Command
            → ActionSystem.validate(...) → Action.execute()
    → Renderer.render_frame()
```

#### Entity Creation Flow
```
EntityManager.create_being("former_human")
  → ContentLoader.get_prototype("former_human") → dict
  → Being.__init__(proto_dict)
    → Component.from_dict() for each component
    → EventHub.emit("on_create", being, level)
      → [hook chain: Level→Module→Core]
  → EntityManager.register(being) → assign UID
  → return being
```

#### Hook Chain Flow
```
EventHub.emit("on_die", victim, killer)
  → for trait in victim.traits:
      → if trait.has_hook("on_die"): trait.on_die(victim, killer)
  → if victim.has_hook("on_die"): victim.on_die(killer)
  → for item in victim.inventory:
      → if item.has_hook("on_die"): item.on_die(victim, killer)
  → level.on_die(victim, killer)
  → for module in active_modules:
      → if module.has_hook("on_die"): module.on_die(victim, killer)
  → core.on_die(victim, killer)
```

## Patterns to Follow

### Pattern 1: Entity-Component-ish (Hybrid)
**What:** Base entity classes (Thing, Being, Item) with pluggable components (traits, perks, effects)

**When:** Always for game entities

**Example:**
```python
@dataclass
class Thing:
    """Base entity with position, sprite, HP, hooks"""
    uid: int
    name: str
    position: Coord
    sprite: Sprite
    hp: int = 0
    armor: int = 0
    components: dict[str, Component] = field(default_factory=dict)
    hooks: set[str] = field(default_factory=set)

    def add_component(self, comp: Component):
        self.components[comp.type] = comp
        self.hooks.update(comp.hooks)

    def has_hook(self, hook_name: str) -> bool:
        return hook_name in self.hooks

class Being(Thing):
    """Living entity with AI, stats, inventory"""
    def __init__(self, proto: dict):
        super().__init__(**proto)
        self.ai: AI | None = proto.get("ai")
        self.inventory: list[Item] = []
        self.traits: list[Trait] = [Trait.from_dict(t) for t in proto.get("traits", [])]

class Item(Thing):
    """Holdable/equippable entity with use behavior"""
    def __init__(self, proto: dict):
        super().__init__(**proto)
        self.item_type: ItemType = proto["item_type"]
        self.usable: bool = proto.get("usable", False)
```

### Pattern 2: Event System with Priority Chains
**What:** Events propagate through ordered listeners (trait→being→item→level→module→core)

**When:** For all game events (68+ hooks from original DoomRL)

**Example:**
```python
class EventHub:
    def __init__(self):
        self.listeners: dict[str, list[tuple[int, Callable]]] = defaultdict(list)
        # Priority: 0=trait, 10=being, 20=item, 30=level, 40=module, 50=core

    def register(self, event: str, callback: Callable, priority: int = 50):
        self.listeners[event].append((priority, callback))
        self.listeners[event].sort(key=lambda x: x[0])

    def emit(self, event: str, *args, **kwargs) -> bool:
        """Returns False if any listener vetoes (for *_check hooks)"""
        for priority, callback in self.listeners[event]:
            result = callback(*args, **kwargs)
            if event.endswith("_check") and result is False:
                return False
        return True

    def emit_chain(self, event: str, source: Thing, *args) -> bool:
        """Emits through entity's component chain, then global chain"""
        # 1. Trait hooks
        for trait in getattr(source, "traits", []):
            if hasattr(trait, f"on_{event}"):
                getattr(trait, f"on_{event}")(source, *args)

        # 2. Entity hook
        if hasattr(source, f"on_{event}"):
            getattr(source, f"on_{event}")(*args)

        # 3. Item hooks (if on being)
        for item in getattr(source, "inventory", []):
            if hasattr(item, f"on_{event}"):
                getattr(item, f"on_{event}")(source, *args)

        # 4-6. Level, Module, Core (registered globally)
        self.emit(event, source, *args)
```

### Pattern 3: Command-Action Split
**What:** Separate intent (Command) from execution (Action)

**When:** All player and NPC actions

**Example:**
```python
@dataclass
class Command:
    """Intent from input or AI"""
    type: CommandType  # MOVE, FIRE, USE, PICKUP, etc.
    target: Coord | None = None
    item: Item | None = None
    alt: bool = False

class Action(ABC):
    """Executable game action with time cost"""
    def __init__(self, actor: Being, time_cost: int = 100):
        self.actor = actor
        self.time_cost = time_cost

    @abstractmethod
    def validate(self) -> bool:
        """Check if action is legal"""

    @abstractmethod
    def execute(self) -> ActionResult:
        """Perform the action, return result"""

class MoveAction(Action):
    def __init__(self, actor: Being, target: Coord):
        super().__init__(actor, time_cost=actor.move_time)
        self.target = target

    def validate(self) -> bool:
        return level.is_walkable(self.target) and not level.being_at(self.target)

    def execute(self) -> ActionResult:
        event_hub.emit("pre_move", self.actor, self.target)
        level.move_entity(self.actor, self.target)
        event_hub.emit("post_move", self.actor, self.target)
        return ActionResult.SUCCESS
```

### Pattern 4: State Machine for Game Flow
**What:** Enum-based state with transition validation

**When:** Top-level game engine

**Example:**
```python
class GameState(Enum):
    START = auto()
    MENU = auto()
    LOADING = auto()
    PLAYING = auto()
    SAVING = auto()
    QUIT = auto()

class Engine:
    def __init__(self):
        self.state = GameState.START
        self.state_handlers = {
            GameState.START: self.handle_start,
            GameState.MENU: self.handle_menu,
            GameState.PLAYING: self.handle_playing,
            # ...
        }

    def set_state(self, new_state: GameState):
        log.debug(f"State transition: {self.state} → {new_state}")
        self.state = new_state

    def main_loop(self):
        while self.state != GameState.QUIT:
            handler = self.state_handlers[self.state]
            handler()
```

### Pattern 5: View Stack for UI
**What:** Push/pop UI layers, only top layer receives input

**When:** All UI (menus, inventory, targeting, character sheet)

**Example:**
```python
class UIStack:
    def __init__(self):
        self.layers: list[UILayer] = []

    def push(self, layer: UILayer):
        if self.layers:
            self.layers[-1].on_blur()
        self.layers.append(layer)
        layer.on_focus()

    def pop(self) -> UILayer | None:
        if not self.layers:
            return None
        layer = self.layers.pop()
        layer.on_close()
        if self.layers:
            self.layers[-1].on_focus()
        return layer

    def handle_input(self, event: tcod.event.Event) -> bool:
        """Top layer handles input"""
        if self.layers:
            return self.layers[-1].handle_input(event)
        return False

    def render(self, console: tcod.Console):
        """Render all layers bottom-to-top"""
        for layer in self.layers:
            layer.render(console)
```

### Pattern 6: Content as Data (YAML/JSON)
**What:** Game entities, levels, items defined in structured data files

**When:** All game content (formerly Lua in DoomRL)

**Example:**
```python
# data/beings.yaml
former_human:
  name: "Former Human"
  ascii: "h"
  color: [139, 69, 19]
  sprite_id: 101
  hp: 20
  armor: 0
  ai: "basic_melee"
  traits: ["undead", "melee_fighter"]
  loot_table: "tier1_human"
  hooks:
    on_die: "play_death_sound"

# Loading
class ContentLoader:
    def __init__(self):
        self.prototypes: dict[str, dict] = {}

    def load_beings(self, path: Path):
        with path.open() as f:
            data = yaml.safe_load(f)
        for being_id, proto in data.items():
            proto["id"] = being_id
            self.prototypes[being_id] = proto

    def get_prototype(self, entity_id: str) -> dict:
        if entity_id not in self.prototypes:
            raise KeyError(f"Unknown entity: {entity_id}")
        return deepcopy(self.prototypes[entity_id])
```

## Anti-Patterns to Avoid

### Anti-Pattern 1: Deep Inheritance Hierarchies
**What:** Complex class trees (Thing→PhysicalThing→LivingThing→MobileCreature→Humanoid→Player)

**Why bad:** Fragile, hard to modify, doesn't match Python's "composition over inheritance" philosophy

**Instead:** Shallow hierarchy (Thing→Being/Item) + components for variation

### Anti-Pattern 2: Global State Everywhere
**What:** `global player`, `global level`, `global game` accessed from anywhere

**Why bad:** Makes testing impossible, hides dependencies, causes circular imports

**Instead:** Pass dependencies explicitly or use dependency injection container. Allow `engine` as single global coordinator.

```python
# BAD
def handle_explosion(pos: Coord):
    global level, player
    for being in level.beings_in_radius(pos, 3):
        being.take_damage(10)
    if distance(player.pos, pos) < 3:
        player.take_damage(10)

# GOOD
def handle_explosion(level: Level, pos: Coord, damage: int = 10):
    for being in level.beings_in_radius(pos, 3):
        being.take_damage(damage)
```

### Anti-Pattern 3: Tight Coupling to tcod APIs
**What:** Direct tcod calls scattered throughout game logic

**Why bad:** Can't swap rendering backend, can't unit test without tcod

**Instead:** Abstract rendering behind interfaces

```python
# BAD
class Being:
    def render(self, console: tcod.Console):
        console.print(self.x, self.y, self.ascii, fg=self.color)

# GOOD
class Being:
    def get_sprite(self) -> Sprite:
        return Sprite(self.ascii, self.color, self.sprite_id)

class Renderer:
    def render_entity(self, entity: Thing, console: tcod.Console):
        sprite = entity.get_sprite()
        console.print(entity.x, entity.y, sprite.ascii, fg=sprite.color)
```

### Anti-Pattern 4: Monolithic Level Generation
**What:** Single 2000-line function that generates entire level

**Why bad:** Untestable, hard to modify, impossible to add new level types

**Instead:** Composable generator toolkit (like DoomRL's Lua generators)

```python
# GOOD
class LevelGenerator:
    def __init__(self, ruleset: dict):
        self.ruleset = ruleset
        self.builders = {
            "rooms": RoomBuilder(),
            "corridors": CorridorBuilder(),
            "caves": CaveBuilder(),
        }

    def generate(self, level: Level, depth: int):
        # Composable pipeline
        layout = self.ruleset["layout"]  # "rooms_and_corridors", "caves", etc.
        self.builders[layout].build(level)
        self.place_stairs(level)
        self.populate_monsters(level, depth)
        self.place_items(level, depth)
```

### Anti-Pattern 5: Hook Spaghetti (Over-Eventing)
**What:** Everything is an event, hooks calling hooks calling hooks

**Why bad:** Control flow becomes incomprehensible, debugging nightmares

**Instead:** Use hooks for cross-cutting concerns (damage modifiers, triggers), not core logic

```python
# BAD - core logic in hooks
def on_move(being, target):
    emit("pre_move", being, target)
    emit("actually_move", being, target)
    emit("post_move", being, target)

# GOOD - hooks augment core logic
def move(being: Being, target: Coord):
    event_hub.emit("pre_move", being, target)  # Traits can veto
    being.position = target
    level.update_spatial(being, target)
    event_hub.emit("post_move", being, target)  # Triggers, effects
```

### Anti-Pattern 6: Pickle for Saves Without Versioning
**What:** `pickle.dump(game_state)` with no schema versioning

**Why bad:** Breaks on code changes, can't migrate old saves

**Instead:** JSON with schema version or pickle + version check + migration system

```python
class SaveSystem:
    SAVE_VERSION = 2

    def save(self, path: Path, engine: Engine):
        data = {
            "version": self.SAVE_VERSION,
            "player": serialize_entity(engine.player),
            "level": serialize_level(engine.level),
            # ...
        }
        with path.open("w") as f:
            json.dump(data, f)

    def load(self, path: Path) -> dict:
        with path.open() as f:
            data = json.load(f)
        if data["version"] < self.SAVE_VERSION:
            data = self.migrate(data, data["version"], self.SAVE_VERSION)
        return data
```

## Build Order / Dependencies

Recommended component build order to minimize integration pain:

### Phase 1: Foundation (No Inter-Dependencies)
1. **Data structures** (`coord.py`, `sprite.py`, `enums.py`)
2. **ContentLoader** (YAML → dict, no entity creation yet)
3. **EventHub** (registration, emission, no actual hooks)

### Phase 2: Core Systems (Depend on Foundation)
4. **Entity base classes** (Thing, Being, Item with minimal logic)
5. **Level/Map** (2D grid, spatial queries, no entities yet)
6. **Renderer** (can draw map tiles, sprites)

### Phase 3: Game Logic (Depend on Core)
7. **EntityManager** (creation from ContentLoader, UID assignment)
8. **ActionSystem** (Command→Action, basic actions: move, wait)
9. **InputHandler** (tcod events → Commands)
10. **Turn system** (player acts, NPCs act in order)

### Phase 4: Game Loop (Integrates Everything)
11. **Engine state machine** (MENU→LOADING→PLAYING)
12. **UI Stack** (basic menu, in-game HUD)
13. **Main loop** (full game cycle)

### Phase 5: Content Systems (Extend Core)
14. **Hook implementations** (connect 68+ hooks to actual behaviors)
15. **AI system** (pathfinding, behavior trees)
16. **Inventory/Equipment** (equip, unequip, slot management)
17. **Combat** (damage calculation, hit/dodge, death)

### Phase 6: Advanced Features (Polish)
18. **Level generation** (procedural maps, rooms, special levels)
19. **SaveSystem** (serialize/deserialize)
20. **ModuleSystem** (discover, load, override content)
21. **UI views** (inventory, character, help, etc.)

### Dependency Graph
```
Foundation Layer (1-3)
    ↓
Core Systems (4-6)
    ↓
Game Logic (7-10)
    ↓
Game Loop (11-13)
    ↓
Content Systems (14-17) + Advanced (18-21) [parallel]
```

## Python-Specific Recommendations

### Use Type Hints Everywhere
```python
def create_being(proto_id: str, position: Coord, level: Level) -> Being:
    proto = content.get_prototype(proto_id)
    being = Being(proto)
    being.position = position
    level.add_entity(being)
    return being
```

### Use Dataclasses for Data Structures
```python
from dataclasses import dataclass, field

@dataclass
class Sprite:
    ascii: str
    color: tuple[int, int, int]
    sprite_id: int = 0
    anim_count: int = 0
```

### Use Enums for Constants
```python
from enum import Enum, auto

class ItemType(Enum):
    WEAPON = auto()
    ARMOR = auto()
    CONSUMABLE = auto()
    AMMO = auto()
```

### Use Protocol for Duck Typing (Interfaces)
```python
from typing import Protocol

class Damageable(Protocol):
    hp: int
    armor: int

    def take_damage(self, amount: int) -> int:
        ...

def apply_explosion(entities: list[Damageable], damage: int):
    for entity in entities:
        entity.take_damage(damage)
```

### Use attrs or pydantic for Schema Validation
```python
from pydantic import BaseModel, Field

class BeingProto(BaseModel):
    id: str
    name: str
    hp: int = Field(gt=0)
    armor: int = Field(ge=0)
    ai: str | None = None
    traits: list[str] = []

    class Config:
        extra = "forbid"  # Catch typos in YAML
```

## Scalability Considerations

| Concern | Small Map (50x50) | Large Map (200x200) | Multiple Levels Loaded |
|---------|-------------------|---------------------|------------------------|
| **Entity lookup** | Linear scan OK | Spatial hash (grid bins) | Spatial hash per level |
| **FOV calculation** | tcod.map.compute_fov() | Same (C implementation) | Cache FOV per level |
| **Pathfinding** | A* every time | Cache paths, async A* | Per-level pathfinding |
| **Event dispatch** | Iterate all listeners | Indexed by event type | Indexed + scoped to level |
| **Rendering** | Render all tiles | Viewport culling | Only render active level |
| **Memory** | Keep all in RAM | Keep all in RAM | Serialize inactive levels |

DoomRL scope (single level active, ~100 entities) means simple approaches work:
- **Entity storage:** Simple list or dict-by-UID
- **Spatial queries:** 2D grid with `beings[x, y]` and `items[x, y]`
- **FOV:** tcod's built-in FOV (fast C code)
- **Events:** Dict of event_name → list of callbacks

## tcod-Specific Patterns

### Console Management
```python
# main.py
context = tcod.context.new_terminal(
    width=80, height=50,
    title="DoomRL",
    vsync=True,
    renderer=tcod.RENDERER_SDL2,
)
root_console = tcod.Console(80, 50)

while True:
    root_console.clear()
    engine.render(root_console)
    context.present(root_console)

    for event in tcod.event.wait():
        action = engine.handle_event(event)
        if action:
            action.execute()
```

### Tileset Loading (Support ASCII + Tiles)
```python
tileset = tcod.tileset.load_tilesheet(
    "data/tiles.png",
    columns=16, rows=16,
    charmap=tcod.tileset.CHARMAP_CP437
)
context = tcod.context.new_terminal(
    tileset=tileset,
    # ...
)
```

### Event Handling Pattern
```python
class InputHandler:
    def handle_event(self, event: tcod.event.Event) -> Command | None:
        if isinstance(event, tcod.event.KeyDown):
            return self.handle_keydown(event)
        elif isinstance(event, tcod.event.MouseButtonDown):
            return self.handle_mousedown(event)
        elif isinstance(event, tcod.event.Quit):
            return Command(CommandType.QUIT)
        return None

    def handle_keydown(self, event: tcod.event.KeyDown) -> Command | None:
        key = event.sym
        if key == tcod.event.K_UP:
            return Command(CommandType.MOVE, offset=Coord(0, -1))
        # ...
```

## Migration Strategy from Pascal/Lua

### Entity Definitions: Lua → YAML
```lua
-- OLD: bin/data/drl/beings.lua
register_being {
  id = "former_human",
  name = "Former Human",
  ascii = "h",
  color = { 139, 69, 19 },
  hp = 20,
  armor = 0,
  OnDie = function(self, killer)
    play_sound("death_human")
  end
}
```

```yaml
# NEW: data/beings.yaml
former_human:
  name: "Former Human"
  ascii: "h"
  color: [139, 69, 19]
  hp: 20
  armor: 0
  hooks:
    on_die: "death_human_sound"
```

Hook implementation moves to Python:
```python
# hooks/being_hooks.py
def death_human_sound(being: Being, killer: Being):
    audio.play_sound("death_human", being.position)

event_hub.register("on_die:former_human", death_human_sound, priority=10)
```

### Hook System: Lua Chains → Python Event System
Pascal's `CallHook` with Lua callbacks → Python EventHub with registered functions

```python
# DoomRL's hook chain: Trait→Being→Item→Level→Module→Core
# Python equivalent:
class EventHub:
    PRIORITY_TRAIT = 0
    PRIORITY_BEING = 10
    PRIORITY_ITEM = 20
    PRIORITY_LEVEL = 30
    PRIORITY_MODULE = 40
    PRIORITY_CORE = 50
```

### State Machine: Pascal Enum → Python Enum
Direct 1:1 mapping:
```python
class GameState(Enum):
    START = auto()       # DSStart
    MENU = auto()        # DSMenu
    LOADING = auto()     # DSLoading
    PLAYING = auto()     # DSPlaying
    SAVING = auto()      # DSSaving
    QUIT = auto()        # DSQuit
```

## Testing Strategy

### Unit Tests (pytest)
```python
# tests/test_combat.py
def test_damage_calculation():
    attacker = Being({"name": "Test", "hp": 10})
    victim = Being({"name": "Target", "hp": 20, "armor": 5})

    damage_dealt = combat.calculate_damage(attacker, victim, base_damage=10)
    assert damage_dealt == 5  # 10 - 5 armor

def test_hooks_chain():
    hub = EventHub()
    results = []

    hub.register("test_event", lambda x: results.append(f"core_{x}"), priority=50)
    hub.register("test_event", lambda x: results.append(f"trait_{x}"), priority=0)

    hub.emit("test_event", "data")
    assert results == ["trait_data", "core_data"]  # Priority order
```

### Integration Tests
```python
def test_full_turn_cycle():
    engine = Engine()
    engine.load_level("test_level.json")

    # Player shoots monster
    cmd = Command(CommandType.FIRE, target=Coord(5, 5))
    action = engine.action_system.create_action(cmd)
    result = action.execute()

    assert result.success
    assert engine.level.being_at(Coord(5, 5)).hp < 20
```

### Property-Based Tests (hypothesis)
```python
from hypothesis import given, strategies as st

@given(st.integers(min_value=1, max_value=100))
def test_fov_symmetry(radius):
    """If A can see B, B can see A"""
    level = create_test_level()
    fov_from_a = level.compute_fov(Coord(10, 10), radius)
    fov_from_b = level.compute_fov(Coord(15, 15), radius)

    if Coord(15, 15) in fov_from_a:
        assert Coord(10, 10) in fov_from_b
```

## Source Confidence

**MEDIUM confidence** - Based on:
- Python roguelike training data (tcod patterns, architecture conventions)
- Direct analysis of existing DoomRL Pascal/Lua architecture (HIGH confidence on source material)
- Standard Python best practices (dataclasses, type hints, Enums)

**Unable to verify** (web tools unavailable):
- Latest tcod API changes (2026)
- Current Python roguelike ecosystem recommendations
- Modern ECS library options (esper, py-ecs)

**Recommend validating:**
1. Check tcod official tutorial for latest architecture patterns: https://python-tcod.readthedocs.io/
2. Review rogueliketutorials.com tcod v2 tutorial for current best practices
3. Check if tcod now recommends ECS over OOP (ecosystem may have shifted)

## Open Questions for Phase-Specific Research

1. **Serialization format:** JSON (readable, versionable) vs Pickle (Python-native, smaller) vs MessagePack (compact, fast)?
2. **Module system:** Python plugins (importlib) vs data-only (YAML overrides)?
3. **Type checking:** mypy strict mode from day 1, or gradual typing?
4. **Async:** Does turn-based roguelike benefit from asyncio for pathfinding/FOV?
5. **Performance:** Profile entity iteration patterns early (list vs dict vs spatial grid)

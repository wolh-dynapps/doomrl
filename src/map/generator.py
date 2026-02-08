"""Procedural level generation using BSP."""

import random
from typing import List, Tuple, TYPE_CHECKING
import tcod.bsp

if TYPE_CHECKING:
    from .level import Level
    from ..data.registry import DataRegistry


class Room:
    """A rectangular room in a dungeon level."""

    def __init__(self, x: int, y: int, width: int, height: int):
        """
        Create a room.

        Args:
            x: Top-left X coordinate
            y: Top-left Y coordinate
            width: Room width
            height: Room height
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height

    @property
    def center(self) -> Tuple[int, int]:
        """Get room center coordinates."""
        center_x = self.x + self.width // 2
        center_y = self.y + self.height // 2
        return (center_x, center_y)

    def intersects(self, other: 'Room') -> bool:
        """Check if this room intersects another room."""
        return (
            self.x <= other.x + other.width and
            self.x + self.width >= other.x and
            self.y <= other.y + other.height and
            self.y + self.height >= other.y
        )


def generate_level(
    width: int,
    height: int,
    dungeon_level: int,
    registry: 'DataRegistry'
) -> 'Level':
    """
    Generate a dungeon level using BSP (Binary Space Partitioning).

    Creates rooms connected by L-shaped corridors.
    Populates with monsters and items based on dungeon level.

    Args:
        width: Level width (typically 80)
        height: Level height (typically 22)
        dungeon_level: Dungeon depth (1 = first level)
        registry: DataRegistry for spawning beings and items

    Returns:
        Generated Level instance
    """
    from .level import Level
    from ..entities.being import Being
    from ..entities.item import Item

    # Create empty level
    level = Level(width, height, dungeon_level)

    # Generate rooms using BSP
    rooms = []
    bsp = tcod.bsp.BSP(x=0, y=0, width=width, height=height)

    # Split into rooms (min room size 6x6, max depth 5)
    bsp.split_recursive(
        depth=5,
        min_width=6,
        min_height=6,
        max_horizontal_ratio=1.5,
        max_vertical_ratio=1.5
    )

    # Create rooms from BSP leaves
    for node in bsp.pre_order():
        if node.children:
            # Not a leaf, skip
            continue

        # Create room with some margin from node boundaries
        room_width = random.randint(node.width // 2, max(node.width - 2, node.width // 2))
        room_height = random.randint(node.height // 2, max(node.height - 2, node.height // 2))
        room_x = node.x + random.randint(1, max(1, node.width - room_width - 1))
        room_y = node.y + random.randint(1, max(1, node.height - room_height - 1))

        room = Room(room_x, room_y, room_width, room_height)
        rooms.append(room)

    # Carve out rooms
    for room in rooms:
        for x in range(room.x, room.x + room.width):
            for y in range(room.y, room.y + room.height):
                if 0 <= x < width and 0 <= y < height:
                    level.set_cell(x, y, 'floor')

    # Connect rooms with L-shaped corridors
    for i in range(len(rooms) - 1):
        room1 = rooms[i]
        room2 = rooms[i + 1]
        create_corridor(level, room1.center, room2.center)

    # Rebuild arrays for FOV/pathfinding
    level.rebuild_arrays()

    # Place player start in first room
    if rooms:
        level.player_start = rooms[0].center

    # Place stairs down in last room
    if len(rooms) > 1:
        stairs_x, stairs_y = rooms[-1].center
        level.set_cell(stairs_x, stairs_y, 'stairs_down')
        level.stairs_down_pos = (stairs_x, stairs_y)
        level.rebuild_arrays()

    # Place stairs up near player start (if not first level)
    if dungeon_level > 1 and rooms:
        stairs_x, stairs_y = rooms[0].center
        # Offset from center a bit
        stairs_x += 1
        if level.get_cell(stairs_x, stairs_y).walkable:
            level.set_cell(stairs_x, stairs_y, 'stairs_up')
            level.stairs_up_pos = (stairs_x, stairs_y)
            level.rebuild_arrays()

    # Populate with monsters (5-12 per level)
    num_monsters = random.randint(5, 12)
    valid_beings = registry.get_beings_for_level(dungeon_level)

    if valid_beings:
        for _ in range(num_monsters):
            # Pick random room (skip first room where player starts)
            room = random.choice(rooms[1:] if len(rooms) > 1 else rooms)

            # Pick random position in room
            x = random.randint(room.x + 1, room.x + room.width - 2)
            y = random.randint(room.y + 1, room.y + room.height - 2)

            # Ensure position is walkable and not occupied
            if level.is_walkable(x, y):
                # Pick random being for this level
                being_data = random.choice(valid_beings)
                being = Being.from_data(being_data)
                level.add_being(being, x, y)

    # Populate with items (3-8 per level)
    num_items = random.randint(3, 8)
    item_types = ['ranged', 'melee', 'armor', 'ammo', 'consumable']

    for _ in range(num_items):
        # Pick random room
        room = random.choice(rooms)

        # Pick random position in room
        x = random.randint(room.x + 1, room.x + room.width - 2)
        y = random.randint(room.y + 1, room.y + room.height - 2)

        # Ensure position is walkable
        if level.get_cell(x, y).walkable:
            # Pick random item type
            item_type = random.choice(item_types)
            items_of_type = registry.get_items_by_type(item_type)

            if items_of_type:
                item_data = random.choice(items_of_type)
                item = Item.from_data(item_data)
                level.add_item(item, x, y)

    return level


def create_corridor(
    level: 'Level',
    start: Tuple[int, int],
    end: Tuple[int, int]
) -> None:
    """
    Create an L-shaped corridor between two points.

    Randomly chooses horizontal-then-vertical or vertical-then-horizontal.

    Args:
        level: Level to carve corridor into
        start: (x, y) start position
        end: (x, y) end position
    """
    x1, y1 = start
    x2, y2 = end

    # Randomly choose direction order
    if random.random() < 0.5:
        # Horizontal first, then vertical
        for x in range(min(x1, x2), max(x1, x2) + 1):
            if 0 <= x < level.width and 0 <= y1 < level.height:
                level.set_cell(x, y1, 'floor')

        for y in range(min(y1, y2), max(y1, y2) + 1):
            if 0 <= x2 < level.width and 0 <= y < level.height:
                level.set_cell(x2, y, 'floor')
    else:
        # Vertical first, then horizontal
        for y in range(min(y1, y2), max(y1, y2) + 1):
            if 0 <= x1 < level.width and 0 <= y < level.height:
                level.set_cell(x1, y, 'floor')

        for x in range(min(x1, x2), max(x1, x2) + 1):
            if 0 <= x < level.width and 0 <= y2 < level.height:
                level.set_cell(x, y2, 'floor')

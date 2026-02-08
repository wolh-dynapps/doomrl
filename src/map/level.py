"""Level class - map grid, beings, items, FOV state."""

from typing import List, Tuple, Optional, TYPE_CHECKING
import numpy as np

from .cell import Cell, CellFactory

if TYPE_CHECKING:
    from ..entities.being import Being
    from ..entities.item import Item


class Level:
    """
    Game level - 2D grid of cells, beings, items, and FOV state.

    Corresponds to TLevel in dflevel.pas.

    Map dimensions: 80 wide x 22 high (full console is 80x25 minus 3 for HUD).
    Uses numpy arrays with order="F" (Fortran/column-major) for tcod compatibility.
    Access pattern: array[x, y] (tcod convention).
    """

    def __init__(self, width: int, height: int, dungeon_level: int):
        """
        Create a new level.

        Args:
            width: Map width in cells
            height: Map height in cells
            dungeon_level: Dungeon depth (1 = first level)
        """
        self.width = width
        self.height = height
        self.dungeon_level = dungeon_level

        # 2D grid of cells
        self.cells: List[List[Cell]] = []
        for x in range(width):
            column = []
            for y in range(height):
                # Initialize with walls
                column.append(CellFactory.create('wall'))
            self.cells.append(column)

        # Numpy arrays for tcod (order="F" for column-major access)
        self.walkable = np.zeros((width, height), dtype=bool, order="F")
        self.transparent = np.zeros((width, height), dtype=bool, order="F")
        self.visible = np.zeros((width, height), dtype=bool, order="F")

        # Entities
        self.beings: List['Being'] = []
        self.items: List['Item'] = []

        # Special locations
        self.player_start: Optional[Tuple[int, int]] = None
        self.stairs_up_pos: Optional[Tuple[int, int]] = None
        self.stairs_down_pos: Optional[Tuple[int, int]] = None

    def get_cell(self, x: int, y: int) -> Cell:
        """
        Get cell at coordinates.

        Args:
            x: X coordinate
            y: Y coordinate

        Returns:
            Cell at position

        Raises:
            IndexError: If coordinates out of bounds
        """
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise IndexError(f"Cell coordinates out of bounds: ({x}, {y})")
        return self.cells[x][y]

    def set_cell(self, x: int, y: int, cell_type: str) -> None:
        """
        Set cell at coordinates to a new type.

        Args:
            x: X coordinate
            y: Y coordinate
            cell_type: Cell type ID like "floor", "wall"

        Raises:
            IndexError: If coordinates out of bounds
        """
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise IndexError(f"Cell coordinates out of bounds: ({x}, {y})")

        new_cell = CellFactory.create(cell_type)
        # Preserve exploration state
        new_cell.explored = self.cells[x][y].explored
        # Preserve items
        new_cell.items = self.cells[x][y].items

        self.cells[x][y] = new_cell

    def rebuild_arrays(self) -> None:
        """
        Rebuild numpy arrays from cell grid.

        Call this after modifying cells to update walkable/transparent arrays.
        """
        for x in range(self.width):
            for y in range(self.height):
                cell = self.cells[x][y]
                self.walkable[x, y] = cell.walkable
                self.transparent[x, y] = cell.transparent

    def update_fov(self, origin: Tuple[int, int], radius: int = 8) -> None:
        """
        Update field of view from an origin point.

        Args:
            origin: (x, y) origin position
            radius: FOV radius in tiles (default 8)
        """
        from .fov import compute_fov

        # Compute FOV using tcod
        self.visible = compute_fov(self.transparent, origin, radius)

        # Mark visible cells as explored
        for x in range(self.width):
            for y in range(self.height):
                if self.visible[x, y]:
                    self.cells[x][y].explored = True

    def is_walkable(self, x: int, y: int) -> bool:
        """
        Check if a position is walkable.

        Args:
            x: X coordinate
            y: Y coordinate

        Returns:
            True if walkable, False otherwise
        """
        if not (0 <= x < self.width and 0 <= y < self.height):
            return False

        # Check cell walkability
        if not self.walkable[x, y]:
            return False

        # Check for blocking beings
        for being in self.beings:
            if being.x == x and being.y == y:
                return False

        return True

    def get_being_at(self, x: int, y: int) -> Optional['Being']:
        """
        Get being at coordinates.

        Args:
            x: X coordinate
            y: Y coordinate

        Returns:
            Being at position, or None
        """
        for being in self.beings:
            if being.x == x and being.y == y:
                return being
        return None

    def add_being(self, being: 'Being', x: int, y: int) -> None:
        """
        Add a being to the level at a position.

        Args:
            being: Being to add
            x: X coordinate
            y: Y coordinate
        """
        being.x = x
        being.y = y
        self.beings.append(being)

    def remove_being(self, being: 'Being') -> None:
        """
        Remove a being from the level.

        Args:
            being: Being to remove
        """
        if being in self.beings:
            self.beings.remove(being)

    def add_item(self, item: 'Item', x: int, y: int) -> None:
        """
        Add an item to the level at a position.

        Args:
            item: Item to add
            x: X coordinate
            y: Y coordinate
        """
        item.x = x
        item.y = y
        self.items.append(item)
        self.cells[x][y].items.append(item)

    def remove_item(self, item: 'Item') -> None:
        """
        Remove an item from the level.

        Args:
            item: Item to remove
        """
        if item in self.items:
            self.items.remove(item)
            # Also remove from cell
            cell = self.cells[item.x][item.y]
            if item in cell.items:
                cell.items.remove(item)

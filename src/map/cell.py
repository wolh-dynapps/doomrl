"""Cell data structure and factory."""

from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from ..entities.item import Item


@dataclass
class Cell:
    """
    Single map cell representing terrain, items, and exploration state.

    Corresponds to map cells in dflevel.pas / dfmap.pas.
    """
    cell_type: str  # "floor", "wall", "door_closed", etc.
    char: str  # ASCII character to display
    fg_color: Tuple[int, int, int]  # Foreground color RGB
    bg_color: Tuple[int, int, int]  # Background color RGB
    walkable: bool  # Can entities move through?
    transparent: bool  # Can vision pass through?
    explored: bool = False  # Has the player seen this cell?
    items: List['Item'] = field(default_factory=list)  # Items on this cell

    def __repr__(self) -> str:
        return f"Cell({self.cell_type}, {self.char})"


class CellFactory:
    """
    Factory for creating cells from type strings.

    Loads cell definitions from cells.yaml and creates Cell instances.
    """
    _cell_templates: Dict[str, Dict] = {}

    @classmethod
    def initialize(cls, cells_data: List[Dict]) -> None:
        """
        Initialize factory with cell definitions from YAML.

        Args:
            cells_data: List of cell definition dicts from cells.yaml
        """
        from ..engine.constants import COLOR_MAP

        cls._cell_templates.clear()

        for cell_def in cells_data:
            cell_id = cell_def['id']

            # Convert color name to RGB tuple
            fg_color_name = cell_def['fg_color']
            bg_color_name = cell_def['bg_color']

            fg_rgb = COLOR_MAP.get(fg_color_name, (255, 255, 255))
            bg_rgb = COLOR_MAP.get(bg_color_name, (0, 0, 0))

            cls._cell_templates[cell_id] = {
                'cell_type': cell_id,
                'name': cell_def['name'],
                'char': cell_def['char'],
                'fg_color': fg_rgb,
                'bg_color': bg_rgb,
                'walkable': cell_def['walkable'],
                'transparent': cell_def['transparent'],
            }

    @classmethod
    def create(cls, cell_type: str) -> Cell:
        """
        Create a cell from a type string.

        Args:
            cell_type: Cell type ID like "floor", "wall", "stairs_down"

        Returns:
            New Cell instance

        Raises:
            KeyError: If cell_type is not registered
        """
        if not cls._cell_templates:
            raise RuntimeError("CellFactory not initialized. Call initialize() first.")

        if cell_type not in cls._cell_templates:
            raise KeyError(f"Unknown cell type: {cell_type}")

        template = cls._cell_templates[cell_type]

        return Cell(
            cell_type=template['cell_type'],
            char=template['char'],
            fg_color=template['fg_color'],
            bg_color=template['bg_color'],
            walkable=template['walkable'],
            transparent=template['transparent'],
            explored=False,
            items=[]
        )

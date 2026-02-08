"""Central data registry for game content."""

from pathlib import Path

from .loader import load_beings, load_cells, load_items
from .models import BeingData, ItemData


class DataRegistry:
    """
    Central registry for all game data.

    Loads and provides access to beings and items from YAML files.
    """

    def __init__(self):
        """Initialize empty registry."""
        self.beings: dict[str, BeingData] = {}
        self.items: dict[str, ItemData] = {}

    def load_all(self, data_dir: Path) -> None:
        """
        Load all data files from directory.

        Args:
            data_dir: Path to data directory containing YAML files

        Raises:
            FileNotFoundError: If data files don't exist
            ValidationError: If data doesn't validate
        """
        cells_path = data_dir / "cells.yaml"
        beings_path = data_dir / "beings.yaml"
        items_path = data_dir / "items.yaml"

        # Load cells (initializes CellFactory)
        if cells_path.exists():
            load_cells(cells_path)

        # Load beings
        if beings_path.exists():
            beings_list = load_beings(beings_path)
            for being in beings_list:
                self.beings[being.id] = being

        # Load items
        if items_path.exists():
            items_list = load_items(items_path)
            for item in items_list:
                self.items[item.id] = item

    def get_being(self, id: str) -> BeingData:
        """
        Get being data by ID.

        Args:
            id: Being ID (prototype ID)

        Returns:
            BeingData instance

        Raises:
            KeyError: If being not found
        """
        if id not in self.beings:
            raise KeyError(f"Being '{id}' not found in registry")
        return self.beings[id]

    def get_item(self, id: str) -> ItemData:
        """
        Get item data by ID.

        Args:
            id: Item ID (prototype ID)

        Returns:
            ItemData instance

        Raises:
            KeyError: If item not found
        """
        if id not in self.items:
            raise KeyError(f"Item '{id}' not found in registry")
        return self.items[id]

    def get_beings_for_level(self, level: int) -> list[BeingData]:
        """
        Get all beings that can spawn on given dungeon level.

        Args:
            level: Dungeon level (1-25)

        Returns:
            List of beings valid for this level
        """
        valid_beings = []
        for being in self.beings.values():
            if being.min_level <= level <= being.max_level:
                valid_beings.append(being)
        return valid_beings

    def get_items_by_type(self, item_type: str) -> list[ItemData]:
        """
        Get all items of given type.

        Args:
            item_type: Item type (ranged, melee, armor, ammo, consumable, boots)

        Returns:
            List of items of that type
        """
        return [item for item in self.items.values() if item.type.lower() == item_type.lower()]

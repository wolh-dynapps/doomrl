"""YAML data loader."""

from pathlib import Path
from typing import Dict, List
import yaml

from .models import BeingData, ItemData
from ..map.cell import CellFactory


def load_yaml(path: Path) -> Dict:
    """
    Load and parse YAML file.

    Args:
        path: Path to YAML file

    Returns:
        Parsed YAML data as dictionary

    Raises:
        FileNotFoundError: If file doesn't exist
        yaml.YAMLError: If YAML is invalid
    """
    with open(path, 'r', encoding='utf-8') as f:
        data = yaml.safe_load(f)
    return data if data is not None else {}


def load_beings(path: Path) -> List[BeingData]:
    """
    Load being definitions from YAML.

    Args:
        path: Path to beings.yaml

    Returns:
        List of validated BeingData instances

    Raises:
        ValidationError: If data doesn't match schema
    """
    data = load_yaml(path)
    beings_list = data.get('beings', [])

    # Validate each being
    validated_beings = []
    for being_dict in beings_list:
        being = BeingData(**being_dict)
        validated_beings.append(being)

    return validated_beings


def load_items(path: Path) -> List[ItemData]:
    """
    Load item definitions from YAML.

    Args:
        path: Path to items.yaml

    Returns:
        List of validated ItemData instances

    Raises:
        ValidationError: If data doesn't match schema
    """
    data = load_yaml(path)
    items_list = data.get('items', [])

    # Validate each item
    validated_items = []
    for item_dict in items_list:
        item = ItemData(**item_dict)
        validated_items.append(item)

    return validated_items


def load_cells(path: Path) -> None:
    """
    Load cell definitions from YAML and initialize CellFactory.

    Args:
        path: Path to cells.yaml

    Raises:
        FileNotFoundError: If file doesn't exist
        yaml.YAMLError: If YAML is invalid
    """
    data = load_yaml(path)
    cells_list = data.get('cells', [])

    # Initialize CellFactory
    CellFactory.initialize(cells_list)

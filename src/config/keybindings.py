"""Keybinding configuration loader.

Loads keybindings from YAML and converts key names to tcod KeySym values.
Supports modifiers (SHIFT+TAB, CTRL+S, etc.).
"""

from pathlib import Path
from typing import Dict, List, Set
import yaml
import tcod.event


class Keybindings:
    """Manages keybindings loaded from YAML configuration."""

    def __init__(self, config_path: Path):
        """Load keybindings from YAML file.

        Args:
            config_path: Path to keybindings.yaml
        """
        self.config_path = config_path
        self.actions: Dict[str, List[int]] = {}
        self._reverse_map: Dict[tuple, str] = {}
        self._load()

    def _load(self) -> None:
        """Load and parse the keybindings YAML."""
        with open(self.config_path, 'r') as f:
            raw_bindings = yaml.safe_load(f)

        for action, key_names in raw_bindings.items():
            if not isinstance(key_names, list):
                key_names = [key_names]

            keysyms = []
            for key_name in key_names:
                # Parse modifier+key format (e.g., "SHIFT+TAB")
                modifiers = set()
                if '+' in key_name:
                    parts = key_name.split('+')
                    for part in parts[:-1]:
                        modifiers.add(part.upper())
                    key_name = parts[-1]

                # Convert key name to tcod KeySym
                # Try both uppercase and lowercase (single letters are lowercase in tcod)
                keysym = None
                try:
                    # Try as-is first (for uppercase keys like UP, DOWN, etc.)
                    keysym = getattr(tcod.event.KeySym, key_name)
                except AttributeError:
                    try:
                        # Try lowercase (for letter keys)
                        keysym = getattr(tcod.event.KeySym, key_name.lower())
                    except AttributeError:
                        print(f"Warning: Unknown key name '{key_name}' for action '{action}'")

                if keysym is not None:
                    keysyms.append(keysym)

                    # Build reverse map for modifier combinations
                    modifier_tuple = tuple(sorted(modifiers))
                    self._reverse_map[(keysym, modifier_tuple)] = action

            self.actions[action] = keysyms

    def get_action(self, keysym: int, modifiers: Set[str] = None) -> str | None:
        """Get the action for a given key and modifiers.

        Args:
            keysym: tcod KeySym value
            modifiers: Set of modifier names (e.g., {'SHIFT', 'CTRL'})

        Returns:
            Action name or None if no binding exists
        """
        if modifiers is None:
            modifiers = set()

        modifier_tuple = tuple(sorted(m.upper() for m in modifiers))

        # Check reverse map for exact match
        if (keysym, modifier_tuple) in self._reverse_map:
            return self._reverse_map[(keysym, modifier_tuple)]

        # Check for no-modifier match if no modifiers were provided
        if not modifier_tuple:
            for action, keysyms in self.actions.items():
                if keysym in keysyms:
                    # Make sure this action doesn't require modifiers
                    if (keysym, ()) in self._reverse_map and self._reverse_map[(keysym, ())] == action:
                        return action

        return None

    def get_keys_for_action(self, action: str) -> List[int]:
        """Get all keysym values bound to an action.

        Args:
            action: Action name

        Returns:
            List of tcod KeySym values
        """
        return self.actions.get(action, [])

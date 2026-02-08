"""Menu system for DoomRL.

Includes main menu, name entry, and generic menu utilities.
"""

from typing import List, Optional, Callable
from src.engine.constants import LIGHTRED, WHITE, LIGHTGRAY


class MenuItem:
    """A single menu item."""

    def __init__(self, text: str, action: Optional[Callable] = None, enabled: bool = True):
        """Create a menu item.

        Args:
            text: Display text
            action: Callback function when selected
            enabled: Whether the item is selectable
        """
        self.text = text
        self.action = action
        self.enabled = enabled


class Menu:
    """Generic menu with selection and navigation."""

    def __init__(self, title: str, items: List[MenuItem]):
        """Initialize menu.

        Args:
            title: Menu title
            items: List of menu items
        """
        self.title = title
        self.items = items
        self.selected_index = 0

        # Move to first enabled item
        self._ensure_valid_selection()

    def _ensure_valid_selection(self) -> None:
        """Ensure selected index points to an enabled item."""
        # Find first enabled item
        for i, item in enumerate(self.items):
            if item.enabled:
                self.selected_index = i
                return

    def move_up(self) -> None:
        """Move selection up."""
        new_index = self.selected_index - 1

        # Wrap to bottom if at top
        if new_index < 0:
            new_index = len(self.items) - 1

        # Find previous enabled item
        attempts = 0
        while attempts < len(self.items):
            if self.items[new_index].enabled:
                self.selected_index = new_index
                return

            new_index -= 1
            if new_index < 0:
                new_index = len(self.items) - 1

            attempts += 1

    def move_down(self) -> None:
        """Move selection down."""
        new_index = self.selected_index + 1

        # Wrap to top if at bottom
        if new_index >= len(self.items):
            new_index = 0

        # Find next enabled item
        attempts = 0
        while attempts < len(self.items):
            if self.items[new_index].enabled:
                self.selected_index = new_index
                return

            new_index += 1
            if new_index >= len(self.items):
                new_index = 0

            attempts += 1

    def select_current(self) -> Optional[Callable]:
        """Get the action for the currently selected item.

        Returns:
            Action callback or None
        """
        if 0 <= self.selected_index < len(self.items):
            return self.items[self.selected_index].action

        return None

    def get_selected_item(self) -> Optional[MenuItem]:
        """Get the currently selected menu item.

        Returns:
            Selected MenuItem or None
        """
        if 0 <= self.selected_index < len(self.items):
            return self.items[self.selected_index]

        return None


class MainMenu(Menu):
    """DoomRL main menu."""

    def __init__(self):
        """Initialize main menu."""
        items = [
            MenuItem("New Game"),
            MenuItem("Load Game"),
            MenuItem("Quit"),
        ]

        super().__init__("DoomRL", items)

    def get_ascii_art(self) -> List[str]:
        """Get DoomRL ASCII art title.

        Returns:
            List of lines for ASCII art
        """
        # Simple DoomRL title - can be enhanced with actual ASCII art
        return [
            "     ____                      ____  _     ",
            "    |  _ \\  ___   ___  _ __ |  _ \\| |    ",
            "    | | | |/ _ \\ / _ \\| '_ \\| |_) | |    ",
            "    | |_| | (_) | (_) | | | |  _ <| |___ ",
            "    |____/ \\___/ \\___/|_| |_|_| \\_\\_____|",
            "",
        ]


class NameEntry:
    """Player name entry screen."""

    MAX_NAME_LENGTH = 20

    def __init__(self):
        """Initialize name entry."""
        self.name = ""
        self.cursor_pos = 0

    def add_char(self, char: str) -> bool:
        """Add a character to the name.

        Args:
            char: Character to add

        Returns:
            True if added, False if at max length
        """
        if len(self.name) >= self.MAX_NAME_LENGTH:
            return False

        self.name = self.name[:self.cursor_pos] + char + self.name[self.cursor_pos:]
        self.cursor_pos += 1
        return True

    def backspace(self) -> bool:
        """Delete character before cursor.

        Returns:
            True if deleted, False if at start
        """
        if self.cursor_pos == 0:
            return False

        self.name = self.name[:self.cursor_pos - 1] + self.name[self.cursor_pos:]
        self.cursor_pos -= 1
        return True

    def delete(self) -> bool:
        """Delete character at cursor.

        Returns:
            True if deleted, False if at end
        """
        if self.cursor_pos >= len(self.name):
            return False

        self.name = self.name[:self.cursor_pos] + self.name[self.cursor_pos + 1:]
        return True

    def move_cursor_left(self) -> bool:
        """Move cursor left.

        Returns:
            True if moved, False if at start
        """
        if self.cursor_pos == 0:
            return False

        self.cursor_pos -= 1
        return True

    def move_cursor_right(self) -> bool:
        """Move cursor right.

        Returns:
            True if moved, False if at end
        """
        if self.cursor_pos >= len(self.name):
            return False

        self.cursor_pos += 1
        return True

    def get_name(self) -> str:
        """Get the entered name.

        Returns:
            Player name (or "Player" if empty)
        """
        return self.name.strip() or "Player"

    def clear(self) -> None:
        """Clear the name entry."""
        self.name = ""
        self.cursor_pos = 0

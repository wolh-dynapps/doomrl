"""Input handling and translation to game commands.

Translates tcod events to GameCommand dataclasses based on current mode.
Supports multiple modes: playing, menu, inventory, targeting, messages.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional

import tcod.event

from src.config.keybindings import Keybindings


class InputMode(Enum):
    """Input mode determines how keys are interpreted."""

    PLAYING = "playing"
    MENU = "menu"
    INVENTORY = "inventory"
    TARGETING = "targeting"
    MESSAGES = "messages"
    NAME_ENTRY = "name_entry"


class CommandType(Enum):
    """Types of game commands."""

    # Movement
    MOVE = "move"
    WAIT = "wait"

    # Actions
    FIRE = "fire"
    RELOAD = "reload"
    PICKUP = "pickup"
    DROP = "drop"
    USE = "use"
    UNLOAD = "unload"
    SWAP_WEAPON = "swap_weapon"

    # UI navigation
    INVENTORY = "inventory"
    EQUIPMENT = "equipment"
    CHARACTER_INFO = "character_info"
    TARGET = "target"
    LOOK = "look"
    MESSAGES = "messages"
    HELP = "help"
    MAIN_MENU = "main_menu"

    # Menu/UI actions
    CONFIRM = "confirm"
    CANCEL = "cancel"
    NEXT = "next"
    PREV = "prev"
    SELECT = "select"
    CURSOR_MOVE = "cursor_move"

    # Text entry
    TEXT_INPUT = "text_input"
    TEXT_BACKSPACE = "text_backspace"
    TEXT_DELETE = "text_delete"


@dataclass
class GameCommand:
    """A command to be processed by the game engine."""

    type: CommandType
    direction: Optional[tuple[int, int]] = None
    target: Optional[tuple[int, int]] = None
    item_index: Optional[int] = None
    slot: Optional[str] = None
    text: Optional[str] = None

    @property
    def is_movement(self) -> bool:
        """Check if this is a movement command."""
        return self.type == CommandType.MOVE


class InputHandler:
    """Translates tcod events to GameCommands based on current mode."""

    # Direction mapping for movement keys
    DIRECTIONS = {
        "move_n": (0, -1),
        "move_ne": (1, -1),
        "move_e": (1, 0),
        "move_se": (1, 1),
        "move_s": (0, 1),
        "move_sw": (-1, 1),
        "move_w": (-1, 0),
        "move_nw": (-1, -1),
    }

    def __init__(self, keybindings: Keybindings):
        """Initialize input handler.

        Args:
            keybindings: Keybindings configuration
        """
        self.keybindings = keybindings
        self.mode = InputMode.PLAYING

    def set_mode(self, mode: InputMode) -> None:
        """Change input mode.

        Args:
            mode: New input mode
        """
        self.mode = mode

    def handle_event(self, event: tcod.event.Event) -> Optional[GameCommand]:
        """Handle a tcod event and return a GameCommand if applicable.

        Args:
            event: tcod event to handle

        Returns:
            GameCommand or None
        """
        if isinstance(event, tcod.event.KeyDown):
            return self._handle_keydown(event)
        elif isinstance(event, tcod.event.TextInput) and self.mode == InputMode.NAME_ENTRY:
            return GameCommand(type=CommandType.TEXT_INPUT, text=event.text)
        elif isinstance(event, tcod.event.Quit):
            return GameCommand(type=CommandType.MAIN_MENU)

        return None

    def _handle_keydown(self, event: tcod.event.KeyDown) -> Optional[GameCommand]:
        """Handle keydown events.

        Args:
            event: KeyDown event

        Returns:
            GameCommand or None
        """
        # Extract modifiers
        modifiers = set()
        if event.mod & tcod.event.Modifier.SHIFT:
            modifiers.add("SHIFT")
        if event.mod & tcod.event.Modifier.CTRL:
            modifiers.add("CTRL")
        if event.mod & tcod.event.Modifier.ALT:
            modifiers.add("ALT")

        # Get action from keybindings
        action = self.keybindings.get_action(event.sym, modifiers)

        if self.mode == InputMode.PLAYING:
            return self._handle_playing_mode(action, event)
        elif self.mode == InputMode.MENU:
            return self._handle_menu_mode(action, event)
        elif self.mode == InputMode.INVENTORY:
            return self._handle_inventory_mode(action, event)
        elif self.mode == InputMode.TARGETING:
            return self._handle_targeting_mode(action, event)
        elif self.mode == InputMode.MESSAGES:
            return self._handle_messages_mode(action, event)
        elif self.mode == InputMode.NAME_ENTRY:
            return self._handle_name_entry_mode(action, event)

        return None

    def _handle_playing_mode(self, action: Optional[str], event: tcod.event.KeyDown) -> Optional[GameCommand]:
        """Handle input in playing mode."""
        if not action:
            return None

        # Movement
        if action in self.DIRECTIONS:
            return GameCommand(type=CommandType.MOVE, direction=self.DIRECTIONS[action])

        # Wait
        if action == "wait":
            return GameCommand(type=CommandType.WAIT)

        # Actions
        action_map = {
            "fire": CommandType.FIRE,
            "reload": CommandType.RELOAD,
            "pickup": CommandType.PICKUP,
            "drop": CommandType.DROP,
            "use": CommandType.USE,
            "unload": CommandType.UNLOAD,
            "swap_weapon": CommandType.SWAP_WEAPON,
            "inventory": CommandType.INVENTORY,
            "equipment": CommandType.EQUIPMENT,
            "character_info": CommandType.CHARACTER_INFO,
            "target": CommandType.TARGET,
            "look": CommandType.LOOK,
            "messages": CommandType.MESSAGES,
            "help": CommandType.HELP,
            "main_menu": CommandType.MAIN_MENU,
        }

        if action in action_map:
            return GameCommand(type=action_map[action])

        return None

    def _handle_menu_mode(self, action: Optional[str], event: tcod.event.KeyDown) -> Optional[GameCommand]:
        """Handle input in menu mode."""
        if not action:
            return None

        # Menu navigation
        if action in ["move_n", "move_nw", "move_ne"]:
            return GameCommand(type=CommandType.CURSOR_MOVE, direction=(0, -1))
        if action in ["move_s", "move_sw", "move_se"]:
            return GameCommand(type=CommandType.CURSOR_MOVE, direction=(0, 1))

        action_map = {
            "confirm": CommandType.CONFIRM,
            "cancel": CommandType.CANCEL,
            "next": CommandType.NEXT,
            "prev": CommandType.PREV,
        }

        if action in action_map:
            return GameCommand(type=action_map[action])

        return None

    def _handle_inventory_mode(self, action: Optional[str], event: tcod.event.KeyDown) -> Optional[GameCommand]:
        """Handle input in inventory mode."""
        # Letter key selection (a-z)
        if event.sym >= tcod.event.KeySym.a and event.sym <= tcod.event.KeySym.z:
            index = event.sym - tcod.event.KeySym.a
            return GameCommand(type=CommandType.SELECT, item_index=index)

        if action == "cancel":
            return GameCommand(type=CommandType.CANCEL)

        return None

    def _handle_targeting_mode(self, action: Optional[str], event: tcod.event.KeyDown) -> Optional[GameCommand]:
        """Handle input in targeting mode."""
        if not action:
            return None

        # Movement keys move the cursor
        if action in self.DIRECTIONS:
            return GameCommand(type=CommandType.CURSOR_MOVE, direction=self.DIRECTIONS[action])

        action_map = {
            "confirm": CommandType.CONFIRM,
            "cancel": CommandType.CANCEL,
            "fire": CommandType.CONFIRM,  # Fire confirms target
        }

        if action in action_map:
            return GameCommand(type=action_map[action])

        return None

    def _handle_messages_mode(self, action: Optional[str], event: tcod.event.KeyDown) -> Optional[GameCommand]:
        """Handle input in message history mode."""
        if not action:
            return None

        # Scroll message history
        if action in ["move_n", "move_nw", "move_ne"]:
            return GameCommand(type=CommandType.CURSOR_MOVE, direction=(0, -1))
        if action in ["move_s", "move_sw", "move_se"]:
            return GameCommand(type=CommandType.CURSOR_MOVE, direction=(0, 1))

        if action in ["cancel", "messages"]:
            return GameCommand(type=CommandType.CANCEL)

        return None

    def _handle_name_entry_mode(self, action: Optional[str], event: tcod.event.KeyDown) -> Optional[GameCommand]:
        """Handle input in name entry mode."""
        # Backspace
        if event.sym == tcod.event.KeySym.BACKSPACE:
            return GameCommand(type=CommandType.TEXT_BACKSPACE)

        # Delete
        if event.sym == tcod.event.KeySym.DELETE:
            return GameCommand(type=CommandType.TEXT_DELETE)

        # Confirm
        if action == "confirm":
            return GameCommand(type=CommandType.CONFIRM)

        # Cancel
        if action == "cancel":
            return GameCommand(type=CommandType.CANCEL)

        # Character input from KeyDown (TextInput events unreliable on WSL2)
        char = self._keysym_to_char(event)
        if char:
            return GameCommand(type=CommandType.TEXT_INPUT, text=char)

        return None

    @staticmethod
    def _keysym_to_char(event: tcod.event.KeyDown) -> Optional[str]:
        """Convert a KeyDown event to a printable character for text input."""
        sym = event.sym
        shift = bool(event.mod & tcod.event.Modifier.SHIFT)

        # Letters a-z
        if tcod.event.KeySym.a <= sym <= tcod.event.KeySym.z:
            char = chr(ord("a") + (sym - tcod.event.KeySym.a))
            return char.upper() if shift else char

        # Number row 0-9
        if tcod.event.KeySym.N0 <= sym <= tcod.event.KeySym.N9:
            return chr(ord("0") + (sym - tcod.event.KeySym.N0))

        # Space
        if sym == tcod.event.KeySym.SPACE:
            return " "

        # Hyphen / underscore
        if sym == tcod.event.KeySym.MINUS:
            return "_" if shift else "-"

        return None

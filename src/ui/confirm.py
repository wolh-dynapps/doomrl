"""Confirmation prompt system for dangerous actions.

Matches original DoomRL confirmation prompts: displays [y/n] message,
blocks until player confirms or cancels.
"""

from collections.abc import Callable
from typing import Optional

import tcod.event


class ConfirmationPrompt:
    """
    Confirmation prompt for dangerous actions.

    Displays a message with [y/n] suffix and waits for player response.
    Used for: save/quit, descend with enemies visible, drop equipped items.
    """

    def __init__(self, message: str, callback: Optional[Callable] = None):
        """
        Initialize confirmation prompt.

        Args:
            message: Prompt message (should include [y/n] suffix)
            callback: Function to call if confirmed (optional)
        """
        self.message = message
        self.callback: Optional[Callable] = callback

    def handle_input(self, key: tcod.event.KeySym) -> Optional[bool]:
        """
        Handle key input for the confirmation prompt.

        Args:
            key: Key symbol pressed

        Returns:
            True if confirmed (y/Y), False if denied (n/N/Escape),
            None if still waiting (any other key)
        """
        if key == tcod.event.KeySym.y:
            return True
        if key in (tcod.event.KeySym.n, tcod.event.KeySym.ESCAPE):
            return False
        # Any other key: still waiting
        return None

    def render(self, console: "tcod.console.Console") -> None:
        """
        Render confirmation prompt on the console.

        Draws the message centered near the bottom of the screen.

        Args:
            console: tcod console to draw on
        """
        import tcod.libtcodpy

        from ..engine.constants import YELLOW

        console.print(
            console.width // 2,
            console.height - 1,
            self.message,
            fg=YELLOW,
            alignment=tcod.libtcodpy.CENTER,
        )


def confirm_action(console: "tcod.console.Console", context: "tcod.context.Context", message: str) -> bool:
    """
    Blocking confirmation prompt (for use outside game loop).

    Displays message and waits for y/n input. This is a synchronous
    alternative to the ConfirmationPrompt class.

    Args:
        console: tcod console
        context: tcod context for presenting
        message: Prompt message (should include [y/n])

    Returns:
        True if confirmed, False if denied
    """
    import tcod.libtcodpy

    from ..engine.constants import YELLOW

    while True:
        console.print(
            console.width // 2,
            console.height - 1,
            message,
            fg=YELLOW,
            alignment=tcod.libtcodpy.CENTER,
        )
        context.present(console)

        for event in tcod.event.wait():
            if isinstance(event, tcod.event.KeyDown):
                if event.sym == tcod.event.KeySym.y:
                    return True
                if event.sym in (tcod.event.KeySym.n, tcod.event.KeySym.ESCAPE):
                    return False

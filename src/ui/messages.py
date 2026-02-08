"""Message log system.

Stores messages with colors, displays with "more" prompt when needed,
and provides scrollable message history.
"""

from typing import List, Tuple


class Message:
    """A single message with text and color."""

    def __init__(self, text: str, color: Tuple[int, int, int]):
        """Create a message.

        Args:
            text: Message text
            color: RGB color tuple
        """
        self.text = text
        self.color = color

    def __repr__(self) -> str:
        return f"Message({self.text!r}, {self.color})"


class MessageLog:
    """Message log with limited visible lines and scrollable history."""

    def __init__(self, visible_lines: int = 3):
        """Initialize message log.

        Args:
            visible_lines: Number of lines to show at once (default 3 like original DoomRL)
        """
        self.messages: List[Message] = []
        self.visible_lines = visible_lines
        self.scroll_offset = 0
        self._needs_more = False

    def add(self, text: str, color: Tuple[int, int, int]) -> None:
        """Add a message to the log.

        Args:
            text: Message text
            color: RGB color tuple
        """
        self.messages.append(Message(text, color))

        # If we're at the bottom and this pushes us over, show "more" prompt
        if self.scroll_offset == 0 and len(self.messages) > self.visible_lines:
            self._needs_more = True

    def get_visible_messages(self) -> List[Message]:
        """Get the currently visible messages.

        Returns:
            List of visible messages (newest at bottom)
        """
        if not self.messages:
            return []

        # Calculate the window
        total = len(self.messages)
        start = max(0, total - self.visible_lines - self.scroll_offset)
        end = total - self.scroll_offset

        return self.messages[start:end]

    def needs_more_prompt(self) -> bool:
        """Check if we need to show a 'more' prompt.

        Returns:
            True if more messages are available and we're at the bottom
        """
        return self._needs_more

    def acknowledge_more(self) -> None:
        """Acknowledge the 'more' prompt (user pressed a key)."""
        self._needs_more = False

    def scroll_up(self, lines: int = 1) -> bool:
        """Scroll up in message history.

        Args:
            lines: Number of lines to scroll

        Returns:
            True if scrolled, False if already at top
        """
        max_offset = max(0, len(self.messages) - self.visible_lines)
        new_offset = min(self.scroll_offset + lines, max_offset)

        if new_offset != self.scroll_offset:
            self.scroll_offset = new_offset
            self._needs_more = False
            return True

        return False

    def scroll_down(self, lines: int = 1) -> bool:
        """Scroll down in message history.

        Args:
            lines: Number of lines to scroll

        Returns:
            True if scrolled, False if already at bottom
        """
        new_offset = max(0, self.scroll_offset - lines)

        if new_offset != self.scroll_offset:
            self.scroll_offset = new_offset
            return True

        return False

    def scroll_to_bottom(self) -> None:
        """Scroll to the bottom (most recent messages)."""
        self.scroll_offset = 0
        self._needs_more = False

    def clear(self) -> None:
        """Clear all messages."""
        self.messages.clear()
        self.scroll_offset = 0
        self._needs_more = False

    def is_at_bottom(self) -> bool:
        """Check if we're viewing the most recent messages.

        Returns:
            True if at bottom of log
        """
        return self.scroll_offset == 0

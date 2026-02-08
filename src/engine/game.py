"""Main game controller and entry point."""

import sys
from pathlib import Path
import tcod
import tcod.event

from src.engine.state_machine import GameStateMachine
from src.engine.hooks import HookSystem
from src.engine.constants import SCREEN_WIDTH, SCREEN_HEIGHT, TITLE, WHITE, BLACK
from src.config.settings import load_settings


class Game:
    """
    Main game controller (equivalent to TDRL in original Pascal).

    Manages the game loop, state machine, hook system, and tcod rendering context.
    """

    def __init__(self):
        """Initialize the game."""
        self.settings = load_settings()
        self.state_machine = GameStateMachine()
        self.hooks = HookSystem(debug_trace=False)

        # Initialize tcod context
        self._init_tcod()

        # Game running flag
        self.running = True

    def _init_tcod(self):
        """Initialize tcod rendering context."""
        # Try to load tileset
        tileset = self._load_tileset()

        # Create tcod context
        self.context = tcod.context.new(
            columns=SCREEN_WIDTH,
            rows=SCREEN_HEIGHT,
            tileset=tileset,
            title=TITLE,
            vsync=self.settings.vsync,
        )

        # Create root console
        self.console = tcod.console.Console(SCREEN_WIDTH, SCREEN_HEIGHT, order="F")

    def _load_tileset(self) -> tcod.tileset.Tileset:
        """
        Load the game tileset.

        Returns:
            Tileset for rendering
        """
        # If custom font path specified, try to load it
        if self.settings.font_path:
            font_path = Path(self.settings.font_path)
            if font_path.exists():
                try:
                    return tcod.tileset.load_tilesheet(
                        str(font_path),
                        columns=16,
                        rows=16,
                        charmap=tcod.tileset.CHARMAP_CP437,
                    )
                except Exception as e:
                    print(f"Warning: Failed to load font {font_path}: {e}")

        # Try default font location
        default_font = Path("data/fonts/terminal16x16_gs_ro.png")
        if default_font.exists():
            try:
                return tcod.tileset.load_tilesheet(
                    str(default_font),
                    columns=16,
                    rows=16,
                    charmap=tcod.tileset.CHARMAP_CP437,
                )
            except Exception as e:
                print(f"Warning: Failed to load default font: {e}")

        # Fallback to tcod's built-in tileset
        return tcod.tileset.load_tilesheet(
            tcod.tileset.CHARMAP_CP437,
            columns=32,
            rows=8,
            charmap=tcod.tileset.CHARMAP_CP437,
        )

    def run(self):
        """Main game loop."""
        # Initialize state machine
        self.state_machine.initialize()

        while self.running:
            # Clear console
            self.console.clear()

            # Render current state
            self._render()

            # Present to screen
            self.context.present(self.console)

            # Handle events
            for event in tcod.event.wait():
                self.context.convert_event(event)
                self._handle_event(event)

    def _render(self):
        """Render current game state."""
        current_state = self.state_machine.current_state.id

        if current_state == "menu":
            self.render_menu()
        elif current_state == "loading":
            self.render_loading()
        elif current_state == "playing":
            self.render_playing()
        elif current_state == "finished":
            self.render_finished()
        else:
            # Default render for other states
            self.console.print(
                x=SCREEN_WIDTH // 2,
                y=SCREEN_HEIGHT // 2,
                string=f"State: {current_state}",
                fg=WHITE,
                bg=BLACK,
                alignment=tcod.libtcodpy.CENTER,
            )

    def _handle_event(self, event: tcod.event.Event):
        """
        Handle tcod events.

        Args:
            event: The event to handle
        """
        if isinstance(event, tcod.event.Quit):
            self.running = False
            return

        # Dispatch to state-specific handlers
        current_state = self.state_machine.current_state.id

        if current_state == "menu":
            self.handle_menu_input(event)
        elif current_state == "playing":
            self.handle_playing_input(event)
        elif current_state == "finished":
            self.handle_finished_input(event)

    def render_menu(self):
        """Render the main menu."""
        self.console.print(
            x=SCREEN_WIDTH // 2,
            y=5,
            string=TITLE,
            fg=WHITE,
            bg=BLACK,
            alignment=tcod.libtcodpy.CENTER,
        )

        self.console.print(
            x=SCREEN_WIDTH // 2,
            y=10,
            string="Press N for New Game",
            fg=WHITE,
            bg=BLACK,
            alignment=tcod.libtcodpy.CENTER,
        )

        self.console.print(
            x=SCREEN_WIDTH // 2,
            y=12,
            string="Press Q to Quit",
            fg=WHITE,
            bg=BLACK,
            alignment=tcod.libtcodpy.CENTER,
        )

    def render_loading(self):
        """Render the loading screen."""
        self.console.print(
            x=SCREEN_WIDTH // 2,
            y=SCREEN_HEIGHT // 2,
            string="Loading...",
            fg=WHITE,
            bg=BLACK,
            alignment=tcod.libtcodpy.CENTER,
        )

    def render_playing(self):
        """Render the playing state."""
        self.console.print(
            x=SCREEN_WIDTH // 2,
            y=SCREEN_HEIGHT // 2,
            string="Playing (stub)",
            fg=WHITE,
            bg=BLACK,
            alignment=tcod.libtcodpy.CENTER,
        )

        self.console.print(
            x=SCREEN_WIDTH // 2,
            y=SCREEN_HEIGHT // 2 + 2,
            string="Press Escape to quit",
            fg=WHITE,
            bg=BLACK,
            alignment=tcod.libtcodpy.CENTER,
        )

    def render_finished(self):
        """Render the finished/game over screen."""
        self.console.print(
            x=SCREEN_WIDTH // 2,
            y=SCREEN_HEIGHT // 2,
            string="Game Over",
            fg=WHITE,
            bg=BLACK,
            alignment=tcod.libtcodpy.CENTER,
        )

    def handle_menu_input(self, event: tcod.event.Event):
        """Handle input in menu state."""
        if isinstance(event, tcod.event.KeyDown):
            if event.sym == tcod.event.KeySym.n:
                self.state_machine.new_game()
                # Auto-transition to playing for now
                self.state_machine.loaded()
            elif event.sym == tcod.event.KeySym.q:
                self.state_machine.exit_game()
                self.running = False

    def handle_playing_input(self, event: tcod.event.Event):
        """Handle input in playing state."""
        if isinstance(event, tcod.event.KeyDown):
            if event.sym == tcod.event.KeySym.ESCAPE:
                self.running = False

    def handle_finished_input(self, event: tcod.event.Event):
        """Handle input in finished state."""
        if isinstance(event, tcod.event.KeyDown):
            self.state_machine.exit_game()
            self.running = False


def main():
    """Entry point for the game."""
    try:
        game = Game()
        game.run()
    except Exception as e:
        print(f"Fatal error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

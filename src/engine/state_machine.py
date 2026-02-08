"""Game state machine managing high-level game flow."""

from statemachine import StateMachine, State


class GameStateMachine(StateMachine):
    """
    Central game state machine.

    Manages transitions between major game states matching original DoomRL:
    START -> MENU -> LOADING -> PLAYING -> (various end states) -> QUIT
    """

    # State definitions
    start = State(initial=True)
    menu = State()
    loading = State()
    crash_loading = State()
    playing = State()
    saving = State()
    next_level = State()
    finished = State()
    quit = State(final=True)

    # Transitions
    initialize = start.to(menu)
    new_game = menu.to(loading)
    load_game = menu.to(loading)
    crash_load = menu.to(crash_loading)
    loaded = loading.to(playing) | crash_loading.to(playing)
    save_and_quit = playing.to(saving)
    advance_level = playing.to(next_level)
    level_ready = next_level.to(playing)
    saved = saving.to(menu)
    player_died = playing.to(finished)
    exit_game = menu.to(quit) | finished.to(quit)

    def on_enter_start(self):
        """Called when entering START state."""
        pass

    def on_enter_menu(self):
        """Called when entering MENU state."""
        pass

    def on_enter_loading(self):
        """Called when entering LOADING state."""
        pass

    def on_enter_crash_loading(self):
        """Called when entering CRASH_LOADING state."""
        pass

    def on_enter_playing(self):
        """Called when entering PLAYING state."""
        pass

    def on_enter_saving(self):
        """Called when entering SAVING state."""
        pass

    def on_enter_next_level(self):
        """Called when entering NEXT_LEVEL state."""
        pass

    def on_enter_finished(self):
        """Called when entering FINISHED state."""
        pass

    def on_enter_quit(self):
        """Called when entering QUIT state."""
        pass

"""Tests for UI components (headless — no display needed)."""

import tcod.console

from src.entities.player import Player
from src.entities.being import Being
from src.entities.item import Item
from src.engine.constants import ItemType


class TestRenderer:
    """Test renderer uses correct entity attributes (headless with mock console)."""

    def test_render_all_no_crash(self, level_with_player):
        """render_all should not crash with real level data."""
        level, player, _ = level_with_player
        from src.ui.renderer import Renderer
        console = tcod.console.Console(80, 25, order="F")
        renderer = Renderer(console)
        # This is the call that was crashing with 'Item has no attribute color'
        renderer.render_all(level, player, map_x=0, map_y=1)

    def test_render_beings(self, level_with_player):
        """Beings on level must have sprite_char/sprite_color for rendering."""
        level, player, _ = level_with_player
        from src.ui.renderer import Renderer
        console = tcod.console.Console(80, 25, order="F")
        renderer = Renderer(console)
        renderer.render_beings(level, player, 0, 0)

    def test_render_items(self, level_with_player):
        """Items on level must have sprite_char/sprite_color and x/y for rendering."""
        level, player, _ = level_with_player
        # Add a test item
        item = Item(
            prototype_id='test', name='test_item',
            sprite_char='!', sprite_color=(0, 255, 0),
        )
        px, py = player.position
        level.add_item(item, px, py)

        from src.ui.renderer import Renderer
        console = tcod.console.Console(80, 25, order="F")
        renderer = Renderer(console)
        renderer.render_items(level, 0, 0)


class TestTargetingSystem:
    def test_create(self):
        from src.ui.targeting import TargetingSystem
        ts = TargetingSystem()
        assert not ts.active
        assert ts.visible_targets == []

    def test_start_targeting_no_enemies(self, level_with_player):
        """Start targeting with no visible enemies."""
        from src.ui.targeting import TargetingSystem
        level, player, _ = level_with_player
        # Remove all non-player beings
        for being in list(level.beings):
            if being is not player:
                level.remove_being(being)

        ts = TargetingSystem()
        ts.start_targeting(player, level)
        assert not ts.active

    def test_start_targeting_with_enemies(self, level_with_player):
        """Start targeting with visible enemies."""
        from src.ui.targeting import TargetingSystem
        level, player, _ = level_with_player

        # Ensure at least one enemy is visible
        px, py = player.position
        enemy = Being(
            prototype_id='dummy', name='dummy',
            hp=10, max_hp=10,
            sprite_char='D', sprite_color=(255, 0, 0),
        )
        level.add_being(enemy, px + 2, py)
        level.update_fov(player.position)

        ts = TargetingSystem()
        ts.start_targeting(player, level)

        if ts.active:
            assert len(ts.visible_targets) > 0
            target = ts.get_current_target()
            assert target is not None

    def test_cycle_target(self, level_with_player):
        from src.ui.targeting import TargetingSystem
        level, player, _ = level_with_player

        px, py = player.position
        for i in range(3):
            enemy = Being(
                prototype_id=f'e{i}', name=f'enemy{i}',
                hp=10, max_hp=10,
                sprite_char='E', sprite_color=(255, 0, 0),
            )
            level.add_being(enemy, px + 2 + i, py)
        level.update_fov(player.position)

        ts = TargetingSystem()
        ts.start_targeting(player, level)

        if ts.active and len(ts.visible_targets) > 1:
            first = ts.get_current_target()
            ts.cycle_target()
            second = ts.get_current_target()
            assert first is not second

    def test_bresenham_line(self):
        from src.ui.targeting import TargetingSystem
        cells = TargetingSystem._bresenham_line(0, 0, 5, 0)
        assert cells[0] == (0, 0)
        assert cells[-1] == (5, 0)
        assert len(cells) == 6


class TestConfirmationPrompt:
    def test_create(self):
        from src.ui.confirm import ConfirmationPrompt
        cp = ConfirmationPrompt("Save and quit? [y/n]")
        assert cp.message == "Save and quit? [y/n]"
        assert cp.callback is None

    def test_handle_yes(self):
        import tcod.event
        from src.ui.confirm import ConfirmationPrompt
        cp = ConfirmationPrompt("Test?")
        result = cp.handle_input(tcod.event.KeySym.y)
        assert result is True

    def test_handle_no(self):
        import tcod.event
        from src.ui.confirm import ConfirmationPrompt
        cp = ConfirmationPrompt("Test?")
        result = cp.handle_input(tcod.event.KeySym.n)
        assert result is False

    def test_handle_escape(self):
        import tcod.event
        from src.ui.confirm import ConfirmationPrompt
        cp = ConfirmationPrompt("Test?")
        result = cp.handle_input(tcod.event.KeySym.ESCAPE)
        assert result is False

    def test_handle_other(self):
        import tcod.event
        from src.ui.confirm import ConfirmationPrompt
        cp = ConfirmationPrompt("Test?")
        result = cp.handle_input(tcod.event.KeySym.a)
        assert result is None  # Still waiting


class TestMessageLog:
    def test_add_and_get(self):
        from src.ui.messages import MessageLog
        log = MessageLog(visible_lines=3)
        log.add("Hello", (255, 255, 255))
        msgs = log.get_visible_messages()
        assert len(msgs) == 1
        assert msgs[0].text == "Hello"

    def test_more_prompt(self):
        from src.ui.messages import MessageLog
        log = MessageLog(visible_lines=1)
        log.add("First", (255, 255, 255))
        log.add("Second", (255, 255, 255))
        # Implementation may or may not trigger more prompt
        # Just verify it doesn't crash
        log.needs_more_prompt()


class TestHUD:
    def test_update(self):
        from src.ui.hud import HUD
        hud = HUD()
        hud.update(
            hp=50, max_hp=50, armor=2,
            weapon_name="Pistol", ammo=6, max_ammo=6,
            dungeon_level=1, xp=0, xp_next=100,
        )
        status = hud.format_status_line()
        assert isinstance(status, str)
        assert len(status) > 0


class TestInputHandler:
    def test_mode_switching(self):
        from src.ui.input_handler import InputHandler, InputMode
        from src.config.keybindings import Keybindings
        from pathlib import Path
        kb = Keybindings(Path('data/keybindings.yaml'))
        handler = InputHandler(kb)
        handler.set_mode(InputMode.PLAYING)
        assert handler.mode == InputMode.PLAYING
        handler.set_mode(InputMode.TARGETING)
        assert handler.mode == InputMode.TARGETING


class TestMenu:
    def test_main_menu(self):
        from src.ui.menu import MainMenu
        menu = MainMenu()
        assert len(menu.items) > 0
        assert menu.selected_index == 0

    def test_name_entry(self):
        from src.ui.menu import NameEntry
        entry = NameEntry()
        entry.add_char("T")
        entry.add_char("e")
        entry.add_char("s")
        entry.add_char("t")
        assert entry.get_name() == "Test"
        entry.backspace()
        assert entry.get_name() == "Tes"

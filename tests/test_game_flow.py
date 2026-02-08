"""Integration tests for complete game flow (headless)."""

from pathlib import Path

from src.engine.constants import WHITE
from src.entities.being import Being
from src.entities.player import Player


class TestGameFlow:
    """Test the complete game flow without a display."""

    def test_new_game_setup(self, registry, hooks):
        """New game creates a playable level with equipped player."""
        from src.systems.ai import MonsterAI
        from src.systems.combat import CombatSystem
        from src.systems.level_manager import LevelManager
        from src.systems.scheduler import TurnScheduler

        player = Player(
            prototype_id="player",
            name="FlowTest",
            sprite_char="@",
            sprite_color=WHITE,
            hp=50,
            max_hp=50,
            armor=0,
            to_hit=0,
            accuracy=0,
            speed=100,
        )

        lm = LevelManager(registry=registry, hooks=hooks)
        level = lm.start_new_game(player)

        # Player should be on the level
        assert player in level.beings
        assert player.position != (0, 0)

        # Combat system should work
        combat = CombatSystem(hooks, level)
        ai = MonsterAI(level, combat_system=combat)
        scheduler = TurnScheduler()
        scheduler.reset(level, player)

        # Should be able to process monster turns without crash
        for being in list(level.beings):
            if being is not player and not being.dead:
                ai.take_turn(being, player)

    def test_level_descent(self, registry, hooks):
        """Player can descend stairs to level 2."""
        from src.systems.level_manager import LevelManager

        player = Player(
            prototype_id="player",
            name="DescentTest",
            sprite_char="@",
            sprite_color=WHITE,
            hp=50,
            max_hp=50,
        )
        lm = LevelManager(registry=registry, hooks=hooks)
        level = lm.start_new_game(player)

        # Move player to stairs
        if level.stairs_down_pos:
            sx, sy = level.stairs_down_pos
            level.remove_being(player)
            level.add_being(player, sx, sy)
            player.position = (sx, sy)

            new_level = lm.descend_stairs(player)
            assert new_level is not None
            assert new_level is not level
            assert lm.current_level_number == 2
            assert player.current_dungeon_level == 2
            assert player in new_level.beings

    def test_bump_attack_flow(self, level_with_player):
        """Bumping into an enemy triggers melee without crash."""
        level, player, _ = level_with_player
        from src.engine.hooks import HookSystem
        from src.systems.combat import CombatSystem

        combat = CombatSystem(HookSystem(), level)

        # Place enemy adjacent
        px, py = player.position
        enemy = Being(
            prototype_id="dummy",
            name="dummy",
            hp=10,
            max_hp=10,
            armor=0,
            sprite_char="D",
            sprite_color=(255, 0, 0),
        )
        level.add_being(enemy, px + 1, py)

        # Simulate bump attack
        target = level.get_being_at(px + 1, py)
        assert target is enemy
        hit = combat.melee_attack(player, target)
        assert isinstance(hit, bool)

    def test_save_load_roundtrip(self, level_with_player):
        """Complete save/load roundtrip preserves game state."""
        import shutil

        from src.systems.save_load import SaveSystem

        level, player, lm = level_with_player
        player.kills = {"imp": 2}
        player.turns_played = 15

        save_dir = Path("/tmp/doomrl_test_flow")
        ss = SaveSystem(save_dir=save_dir)
        try:
            # Build state
            state = {
                "version": "1.0.0",
                "player": ss.serialize_player(player),
                "level": ss.serialize_level(level),
                "level_number": lm.current_level_number,
                "turn_count": 15,
                "messages": [],
            }

            # Save
            assert ss.save_game(state)
            assert ss.has_save()

            # Load
            loaded = ss.load_game()
            assert loaded is not None
            assert not ss.has_save()

            # Restore
            restored_player = ss.deserialize_player(loaded["player"])
            restored_level = ss.deserialize_level(loaded["level"])

            assert restored_player.name == player.name
            assert restored_player.hp == player.hp
            assert restored_player.kills == {"imp": 2}
            assert restored_level.width == level.width
        finally:
            shutil.rmtree(save_dir, ignore_errors=True)

    def test_player_death_mortem(self, level_with_player):
        """Player death generates valid mortem."""
        from src.systems.mortem import MortemGenerator

        _, player, lm = level_with_player
        player.hp = 0
        player.kills = {"former": 3}
        player.turns_played = 100

        mg = MortemGenerator()
        killer = Being(prototype_id="imp", name="imp", hp=10, max_hp=10)
        cause = mg.generate_cause_of_death(player, killer)
        mortem = mg.generate_mortem(player, cause, killer, lm.current_level_number, 100)

        assert player.name in mortem
        assert "-- Kills --" in mortem
        assert "-- Equipment --" in mortem
        score = mg.calculate_score(player)
        assert score > 0

    def test_render_playing_state(self, level_with_player):
        """Full playing state render (map + entities + HUD) without crash."""
        import tcod.console

        from src.ui.hud import HUD
        from src.ui.messages import MessageLog
        from src.ui.renderer import Renderer

        level, player, lm = level_with_player

        console = tcod.console.Console(80, 25, order="F")
        renderer = Renderer(console)
        hud = HUD()
        log = MessageLog(visible_lines=3)

        # Render map + entities
        renderer.render_all(level, player, map_x=0, map_y=1)

        # Render HUD
        weapon = player.get_equipped_weapon()
        hud.update(
            hp=player.hp,
            max_hp=player.max_hp,
            armor=0,
            weapon_name=weapon.name if weapon else "Fists",
            ammo=weapon.ammo_current if weapon else 0,
            max_ammo=weapon.ammo_max if weapon else 0,
            dungeon_level=lm.current_level_number,
            xp=player.experience,
            xp_next=player.xp_for_next_level(),
        )
        status = hud.format_status_line()
        console.print(0, 23, status)

        # Render messages
        log.add("Test message", (255, 255, 255))
        msgs = log.get_visible_messages()
        for msg in msgs[-1:]:
            console.print(0, 0, msg.text, fg=msg.color)

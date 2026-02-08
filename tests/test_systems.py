"""Tests for game systems: combat, AI, scheduler, inventory, level manager, save/load, mortem."""

import shutil
from pathlib import Path

from src.engine.constants import ItemType
from src.entities.being import Being
from src.entities.item import Item
from src.entities.player import Player


class TestLevelManager:
    def test_start_new_game(self, level_with_player):
        level, player, lm = level_with_player
        assert lm.current_level_number == 1
        assert level is not None
        assert player in level.beings
        assert player.position != (0, 0)

    def test_starting_equipment(self, level_with_player):
        _, player, _ = level_with_player
        weapon = player.get_equipped_weapon()
        # Should have a weapon (pistol)
        assert weapon is not None, "Player should start with a weapon"
        assert weapon.is_weapon()

    def test_level_messages(self, registry, hooks):
        from src.systems.level_manager import LevelManager

        lm = LevelManager(registry=registry, hooks=hooks)
        assert "Phobos" in lm.get_level_message(1)
        assert "Phobos" in lm.get_level_message(8)
        assert "Deimos" in lm.get_level_message(9)
        assert "Hell" in lm.get_level_message(17)
        assert "final" in lm.get_level_message(25).lower() or "Hell" in lm.get_level_message(25)

    def test_descend_stairs(self, level_with_player):
        level, player, lm = level_with_player
        # Move player to stairs
        if level.stairs_down_pos:
            sx, sy = level.stairs_down_pos
            level.remove_being(player)
            level.add_being(player, sx, sy)
            player.position = (sx, sy)
            new_level = lm.descend_stairs(player)
            assert new_level is not None
            assert lm.current_level_number == 2
            assert player.current_dungeon_level == 2


class TestCombatSystem:
    def test_melee_attack(self, level_with_player):
        level, player, _ = level_with_player
        from src.engine.hooks import HookSystem
        from src.systems.combat import CombatSystem

        combat = CombatSystem(HookSystem(), level)

        target = Being(
            prototype_id="dummy",
            name="dummy",
            hp=100,
            max_hp=100,
            armor=0,
            sprite_char="D",
            sprite_color=(255, 0, 0),
        )
        px, py = player.position
        level.add_being(target, px + 1, py)

        # Should be able to melee adjacent target
        result = combat.melee_attack(player, target)
        # Result is random, but should not crash
        assert isinstance(result, bool)

    def test_ranged_attack(self, level_with_player):
        level, player, _ = level_with_player
        from src.engine.hooks import HookSystem
        from src.systems.combat import CombatSystem

        combat = CombatSystem(HookSystem(), level)

        weapon = player.get_equipped_weapon()
        if weapon is None or weapon.item_type != ItemType.RANGED:
            return  # Skip if no ranged weapon

        target = Being(
            prototype_id="dummy",
            name="dummy",
            hp=100,
            max_hp=100,
            armor=0,
            sprite_char="D",
            sprite_color=(255, 0, 0),
        )
        px, py = player.position
        # Place target a few tiles away
        level.add_being(target, px + 5, py)

        result = combat.ranged_attack(player, target, weapon)
        assert isinstance(result, bool)

    def test_reload(self, level_with_player):
        level, player, _ = level_with_player
        from src.engine.hooks import HookSystem
        from src.systems.combat import CombatSystem

        combat = CombatSystem(HookSystem(), level)

        weapon = player.get_equipped_weapon()
        if weapon is None or not weapon.ammo_type:
            return

        # Drain some ammo
        weapon.ammo_current = 1

        # Need matching ammo in inventory
        ammo = Item(
            prototype_id=weapon.ammo_type,
            name="test ammo",
            item_type=ItemType.AMMO,
            stackable=True,
            stack_count=10,
        )
        player.add_to_inventory(ammo)

        result = combat.reload_weapon(player, weapon)
        assert result is True
        assert weapon.ammo_current > 1


class TestScheduler:
    def test_create_and_reset(self, level_with_player):
        level, player, _ = level_with_player
        from src.systems.scheduler import TurnScheduler

        scheduler = TurnScheduler()
        scheduler.reset(level, player)
        # Should not crash


class TestInventorySystem:
    def test_pickup_item(self, level_with_player):
        level, player, _ = level_with_player
        from src.engine.hooks import HookSystem
        from src.systems.inventory import InventorySystem

        inv = InventorySystem()

        # Place an item at player's position
        item = Item(prototype_id="test_item", name="health globe")
        px, py = player.position
        level.add_item(item, px, py)

        picked_up = inv.pickup_item(player, level, HookSystem())
        assert picked_up is not None


class TestAI:
    def test_monster_ai_take_turn(self, level_with_player):
        level, player, _ = level_with_player
        from src.engine.hooks import HookSystem
        from src.systems.ai import MonsterAI
        from src.systems.combat import CombatSystem

        combat = CombatSystem(HookSystem(), level)
        ai = MonsterAI(level, combat_system=combat)

        # Process all monster turns without crash
        for being in list(level.beings):
            if being is not player and not being.dead:
                ai.take_turn(being, player)


class TestSaveLoad:
    def test_save_and_load(self):
        from src.systems.save_load import SaveSystem

        save_dir = Path("/tmp/doomrl_test_save")
        ss = SaveSystem(save_dir=save_dir)
        try:
            state = {
                "version": "1.0.0",
                "player": {"name": "Test", "hp": 50},
                "level_number": 3,
                "turn_count": 100,
            }
            assert ss.save_game(state)
            assert ss.has_save()

            loaded = ss.load_game()
            assert loaded is not None
            assert loaded["level_number"] == 3
            assert not ss.has_save()  # Deleted on load (permadeath)
        finally:
            shutil.rmtree(save_dir, ignore_errors=True)

    def test_crash_save(self):
        from src.systems.save_load import SaveSystem

        save_dir = Path("/tmp/doomrl_test_crash")
        ss = SaveSystem(save_dir=save_dir)
        try:
            state = {"version": "1.0.0", "player": {"name": "Crash"}, "level_number": 1, "turn_count": 0}
            assert ss.crash_save(state)
            assert ss.has_crash_save()

            loaded = ss.load_crash_save()
            assert loaded is not None
            assert not ss.has_crash_save()
        finally:
            shutil.rmtree(save_dir, ignore_errors=True)

    def test_version_compatibility(self):
        from src.systems.save_load import SaveSystem

        ss = SaveSystem()
        assert ss.is_save_compatible("1.0.0")
        assert ss.is_save_compatible("1.5.0")
        assert not ss.is_save_compatible("2.0.0")

    def test_serialize_roundtrip_player(self, level_with_player):
        """Full serialization roundtrip for player."""
        from src.systems.save_load import SaveSystem

        _, player, _ = level_with_player
        player.kills = {"imp": 3}
        player.turns_played = 42

        data = SaveSystem.serialize_player(player)
        restored = SaveSystem.deserialize_player(data)

        assert restored.name == player.name
        assert restored.hp == player.hp
        assert restored.kills == player.kills
        assert restored.turns_played == 42

    def test_serialize_roundtrip_item(self, registry):
        """Full serialization roundtrip for item."""
        from src.systems.save_load import SaveSystem

        item_data = registry.get_item("pistol")
        pistol = Item.from_data(item_data)

        data = SaveSystem.serialize_item(pistol)
        restored = SaveSystem.deserialize_item(data)

        assert restored.name == pistol.name
        assert restored.ammo_current == pistol.ammo_current
        assert restored.item_type == pistol.item_type

    def test_serialize_roundtrip_level(self, level_with_player):
        """Full serialization roundtrip for level."""
        from src.systems.save_load import SaveSystem

        level, player, _ = level_with_player

        data = SaveSystem.serialize_level(level)
        restored = SaveSystem.deserialize_level(data)

        assert restored.width == level.width
        assert restored.height == level.height
        assert restored.dungeon_level == level.dungeon_level
        assert restored.stairs_down_pos == level.stairs_down_pos


class TestMortem:
    def test_generate_mortem(self):
        from src.systems.mortem import MortemGenerator

        player = Player(
            prototype_id="player",
            name="TestMarine",
            hp=0,
            max_hp=50,
            experience=250,
            player_level=3,
        )
        player.kills = {"former": 5, "imp": 3}
        player.turns_played = 350
        player.deepest_level = 7

        mg = MortemGenerator()
        killer = Being(prototype_id="imp", name="imp", hp=12, max_hp=12)
        mortem = mg.generate_mortem(player, "killed by an imp", killer, 7, 350)

        assert "TestMarine" in mortem
        assert "killed by an imp" in mortem
        assert "level 3 Marine" in mortem
        assert "Phobos" in mortem
        assert "-- Kills --" in mortem
        assert "-- Equipment --" in mortem

    def test_cause_of_death(self):
        from src.systems.mortem import MortemGenerator

        mg = MortemGenerator()
        player = Player(prototype_id="player", name="Test", hp=0, max_hp=50)
        killer = Being(prototype_id="imp", name="imp", hp=12, max_hp=12)

        cause = mg.generate_cause_of_death(player, killer)
        assert "imp" in cause

        cause_none = mg.generate_cause_of_death(player, None)
        assert isinstance(cause_none, str)

    def test_location_names(self):
        from src.systems.mortem import MortemGenerator

        mg = MortemGenerator()
        assert "Phobos" in mg.get_location_name(1)
        assert "Deimos" in mg.get_location_name(9)
        assert "Hell" in mg.get_location_name(17)

    def test_score_calculation(self):
        from src.systems.mortem import MortemGenerator

        mg = MortemGenerator()
        player = Player(
            prototype_id="player",
            name="Test",
            hp=0,
            max_hp=50,
            experience=100,
        )
        player.kills = {"imp": 5}
        player.deepest_level = 3
        score = mg.calculate_score(player)
        assert score > 0

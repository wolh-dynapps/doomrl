"""Tests for entity hierarchy: Thing, Being, Player, Item."""

from src.entities.thing import Thing
from src.entities.being import Being
from src.entities.player import Player
from src.entities.item import Item, DiceRoll
from src.engine.constants import ItemType, DamageType


class TestThing:
    def test_create_default(self):
        t = Thing()
        assert t.hp == 0
        assert t.position == (0, 0)
        assert t.sprite_char == '?'
        assert isinstance(t.sprite_color, tuple)
        assert len(t.sprite_color) == 3

    def test_is_alive(self):
        t = Thing(hp=10, max_hp=10)
        assert t.is_alive()
        t.hp = 0
        assert not t.is_alive()

    def test_has_required_attributes(self):
        """Ensure renderer-expected attributes exist."""
        t = Thing()
        assert hasattr(t, 'sprite_char')
        assert hasattr(t, 'sprite_color')
        assert hasattr(t, 'position')
        assert hasattr(t, 'name')


class TestBeing:
    def test_create_default(self):
        b = Being(prototype_id='test', name='test_being', hp=10, max_hp=10)
        assert b.speed == 100
        assert b.inventory == []
        assert b.dead is False

    def test_die(self):
        b = Being(prototype_id='test', name='test', hp=10, max_hp=10)
        b.die()
        assert b.dead
        assert b.hp == 0

    def test_inventory_operations(self):
        b = Being(prototype_id='test', name='test', hp=10, max_hp=10)
        item = Item(prototype_id='sword', name='sword')
        assert b.add_to_inventory(item)
        assert len(b.inventory) == 1
        assert b.remove_from_inventory(item)
        assert len(b.inventory) == 0

    def test_from_data(self, registry):
        """Test Being.from_data with real data."""
        being_data = registry.get_being('former')
        being = Being.from_data(being_data)
        assert being.name
        assert being.hp > 0
        assert isinstance(being.sprite_char, str)
        assert isinstance(being.sprite_color, tuple)
        assert len(being.sprite_color) == 3

    def test_has_x_y_after_level_placement(self, level_with_player):
        """Beings placed on level get .x and .y attributes."""
        level, player, _ = level_with_player
        for being in level.beings:
            assert hasattr(being, 'x')
            assert hasattr(being, 'y')
            assert isinstance(being.x, int)
            assert isinstance(being.y, int)


class TestPlayer:
    def test_create(self, player):
        assert player.name == 'TestMarine'
        assert player.hp == 50
        assert player.ai_type == 'player'

    def test_equipment_slots(self, player):
        assert 'weapon' in player.equipment
        assert 'armor' in player.equipment
        assert 'boots' in player.equipment

    def test_xp_system(self, player):
        threshold = player.xp_for_next_level()
        assert threshold > 0
        assert not player.gain_xp(threshold - 1)
        assert player.gain_xp(1)  # Now should level up
        assert player.player_level == 2

    def test_record_kill(self, player):
        victim = Being(prototype_id='imp', name='imp', hp=0, max_hp=12)
        player.record_kill(victim)
        assert player.kills.get('imp') == 1
        player.record_kill(victim)
        assert player.kills.get('imp') == 2

    def test_equip_weapon(self, player, registry):
        """Player can equip items from registry."""
        pistol_data = registry.get_item('pistol')
        pistol = Item.from_data(pistol_data)
        player.equipment['weapon'] = pistol
        assert player.get_equipped_weapon() is pistol
        assert pistol.is_weapon()


class TestItem:
    def test_create_default(self):
        item = Item(prototype_id='test', name='test_item')
        assert hasattr(item, 'sprite_char')
        assert hasattr(item, 'sprite_color')

    def test_from_data(self, registry):
        """Test Item.from_data with real data."""
        item_data = registry.get_item('pistol')
        item = Item.from_data(item_data)
        assert item.name
        assert item.is_weapon()
        assert isinstance(item.sprite_char, str)
        assert isinstance(item.sprite_color, tuple)
        assert len(item.sprite_color) == 3

    def test_ranged_weapon_properties(self, registry):
        item_data = registry.get_item('pistol')
        pistol = Item.from_data(item_data)
        assert pistol.item_type == ItemType.RANGED
        assert pistol.ammo_current > 0
        assert pistol.ammo_max > 0
        assert pistol.can_fire()

    def test_ammo_depletion(self, registry):
        item_data = registry.get_item('pistol')
        pistol = Item.from_data(item_data)
        original_ammo = pistol.ammo_current
        pistol.ammo_current -= 1
        assert pistol.ammo_current == original_ammo - 1
        pistol.ammo_current = 0
        assert not pistol.can_fire()

    def test_damage_roll(self, registry):
        item_data = registry.get_item('pistol')
        pistol = Item.from_data(item_data)
        assert pistol.damage_dice
        damage = pistol.roll_damage()
        assert damage > 0


class TestDiceRoll:
    def test_parse_simple(self):
        d = DiceRoll.parse("2d6")
        assert d.num_dice == 2
        assert d.num_sides == 6
        assert d.bonus == 0

    def test_parse_with_bonus(self):
        d = DiceRoll.parse("3d4+5")
        assert d.num_dice == 3
        assert d.num_sides == 4
        assert d.bonus == 5

    def test_roll_range(self):
        d = DiceRoll.parse("1d6")
        for _ in range(100):
            result = d.roll()
            assert 1 <= result <= 6

"""Tests for map system: Level, Cell, generator, FOV."""

from src.entities.being import Being
from src.entities.item import Item
from src.map.cell import CellFactory
from src.map.generator import generate_level
from src.map.level import Level


class TestLevel:
    def test_create(self, registry):
        level = Level(80, 22, 1)
        assert level.width == 80
        assert level.height == 22

    def test_add_remove_being(self, registry):
        level = generate_level(80, 22, 1, registry)
        being = Being(prototype_id="test", name="test", hp=10, max_hp=10)
        level.add_being(being, 5, 5)
        assert being in level.beings
        assert being.x == 5
        assert being.y == 5
        level.remove_being(being)
        assert being not in level.beings

    def test_add_remove_item(self, registry):
        level = generate_level(80, 22, 1, registry)
        item = Item(prototype_id="test", name="test_item")
        # Find a walkable cell
        for x in range(level.width):
            for y in range(level.height):
                if level.walkable[x, y]:
                    level.add_item(item, x, y)
                    assert item in level.items
                    assert item.x == x
                    assert item.y == y
                    return
        raise AssertionError("No walkable cell found")

    def test_get_being_at(self, registry):
        level = generate_level(80, 22, 1, registry)
        being = Being(prototype_id="test", name="test", hp=10, max_hp=10)
        level.add_being(being, 5, 5)
        found = level.get_being_at(5, 5)
        assert found is being
        assert level.get_being_at(6, 6) is None

    def test_fov_update(self, registry):
        level = generate_level(80, 22, 1, registry)
        start = level.player_start or (5, 5)
        level.update_fov(start)
        # Player's position should be visible
        assert level.visible[start[0], start[1]]

    def test_stairs_exist(self, registry):
        level = generate_level(80, 22, 1, registry)
        assert level.stairs_down_pos is not None
        assert level.player_start is not None


class TestCellFactory:
    def test_create_floor(self, registry):
        cell = CellFactory.create("floor")
        assert cell.walkable
        assert cell.transparent
        assert cell.cell_type == "floor"

    def test_create_wall(self, registry):
        cell = CellFactory.create("wall")
        assert not cell.walkable
        assert not cell.transparent

    def test_cell_has_render_attributes(self, registry):
        """Cells must have attributes the renderer uses."""
        cell = CellFactory.create("floor")
        assert hasattr(cell, "char")
        assert hasattr(cell, "fg_color")
        assert hasattr(cell, "bg_color")
        assert isinstance(cell.fg_color, tuple)
        assert len(cell.fg_color) == 3


class TestGenerator:
    def test_generate_level(self, registry):
        level = generate_level(80, 22, 1, registry)
        assert level.width == 80
        assert level.height == 22
        assert level.dungeon_level == 1

    def test_level_has_walkable_area(self, registry):
        level = generate_level(80, 22, 1, registry)
        walkable_count = 0
        for x in range(level.width):
            for y in range(level.height):
                if level.walkable[x, y]:
                    walkable_count += 1
        assert walkable_count > 50, f"Level has too few walkable cells: {walkable_count}"

    def test_level_has_monsters(self, registry):
        level = generate_level(80, 22, 1, registry)
        assert len(level.beings) > 0

    def test_monsters_have_render_attributes(self, registry):
        """All beings on the level must have sprite_char and sprite_color."""
        level = generate_level(80, 22, 1, registry)
        for being in level.beings:
            assert hasattr(being, "sprite_char"), f"{being.name} missing sprite_char"
            assert hasattr(being, "sprite_color"), f"{being.name} missing sprite_color"
            assert isinstance(being.sprite_color, tuple), f"{being.name} sprite_color is not tuple"
            assert len(being.sprite_color) == 3, f"{being.name} sprite_color wrong length"
            assert hasattr(being, "x"), f"{being.name} missing x"
            assert hasattr(being, "y"), f"{being.name} missing y"

"""Console renderer using tcod."""

from typing import Tuple, TYPE_CHECKING
import tcod.console

if TYPE_CHECKING:
    from ..map.level import Level
    from ..entities.player import Player


class Renderer:
    """
    Handles all tcod console rendering.

    Renders the 80x22 map area with FOV-based visibility:
    - Bright colors for cells in FOV
    - Dimmed colors for explored but not visible
    - Black for unexplored
    """

    def __init__(self, console: tcod.console.Console):
        """
        Initialize renderer.

        Args:
            console: tcod Console to render to
        """
        self.console = console

    def render_all(
        self,
        level: 'Level',
        player: 'Player',
        map_x: int = 0,
        map_y: int = 0,
        map_width: int = 80,
        map_height: int = 22
    ) -> None:
        """
        Render everything: map, items, beings.

        Args:
            level: Current level
            player: Player entity
            map_x: Map area X offset in console
            map_y: Map area Y offset in console
            map_width: Map area width
            map_height: Map area height
        """
        self.render_map(level, map_x, map_y, map_width, map_height)
        self.render_items(level, map_x, map_y)
        self.render_beings(level, player, map_x, map_y)

    def render_map(
        self,
        level: 'Level',
        offset_x: int = 0,
        offset_y: int = 0,
        width: int = 80,
        height: int = 22
    ) -> None:
        """
        Render map cells with FOV-based visibility.

        Args:
            level: Level to render
            offset_x: X offset in console
            offset_y: Y offset in console
            width: Render width
            height: Render height
        """
        for x in range(min(width, level.width)):
            for y in range(min(height, level.height)):
                cell = level.get_cell(x, y)
                visible = level.visible[x, y]

                if visible:
                    # Bright - in FOV
                    fg = cell.fg_color
                    bg = cell.bg_color
                elif cell.explored:
                    # Dimmed - explored but not visible
                    fg = self.dim_color(cell.fg_color)
                    bg = cell.bg_color
                else:
                    # Black - unexplored
                    continue

                self.console.print(
                    x + offset_x,
                    y + offset_y,
                    cell.char,
                    fg=fg,
                    bg=bg
                )

    def render_beings(
        self,
        level: 'Level',
        player: 'Player',
        offset_x: int = 0,
        offset_y: int = 0
    ) -> None:
        """
        Render beings (monsters and player).

        Only renders beings in FOV. Player rendered last.

        Args:
            level: Level containing beings
            player: Player entity
            offset_x: X offset in console
            offset_y: Y offset in console
        """
        from ..engine.constants import COLOR_MAP

        # Render monsters first
        for being in level.beings:
            if being is player:
                continue  # Render player last

            if level.visible[being.x, being.y]:
                fg = COLOR_MAP.get(being.color, (255, 255, 255))
                self.console.print(
                    being.x + offset_x,
                    being.y + offset_y,
                    being.char,
                    fg=fg
                )

        # Render player last (on top)
        if level.visible[player.x, player.y]:
            fg = COLOR_MAP.get(player.color, (255, 255, 255))
            self.console.print(
                player.x + offset_x,
                player.y + offset_y,
                player.char,
                fg=fg
            )

    def render_items(
        self,
        level: 'Level',
        offset_x: int = 0,
        offset_y: int = 0
    ) -> None:
        """
        Render items on the ground.

        Only renders items in FOV.

        Args:
            level: Level containing items
            offset_x: X offset in console
            offset_y: Y offset in console
        """
        from ..engine.constants import COLOR_MAP

        for item in level.items:
            if level.visible[item.x, item.y]:
                fg = COLOR_MAP.get(item.color, (255, 255, 255))
                self.console.print(
                    item.x + offset_x,
                    item.y + offset_y,
                    item.char,
                    fg=fg
                )

    @staticmethod
    def dim_color(color: Tuple[int, int, int]) -> Tuple[int, int, int]:
        """
        Dim a color by halving RGB values.

        Used for explored-but-not-visible tiles.

        Args:
            color: RGB tuple (0-255 each)

        Returns:
            Dimmed RGB tuple
        """
        r, g, b = color
        return (r // 2, g // 2, b // 2)

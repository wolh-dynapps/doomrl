"""Heads-Up Display (HUD) for showing player stats.

Displays HP (color-coded), armor, weapon [ammo], dungeon level, and XP
in the bottom 3 rows of the screen.
"""

from typing import Optional, Tuple


class HUD:
    """Heads-Up Display showing player vitals."""

    def __init__(self):
        """Initialize HUD."""
        self.hp = 100
        self.max_hp = 100
        self.armor = 0
        self.weapon_name = "Pistol"
        self.ammo = 8
        self.max_ammo = 8
        self.dungeon_level = 1
        self.xp = 0
        self.xp_next = 100

    def update(
        self,
        hp: int,
        max_hp: int,
        armor: int,
        weapon_name: str,
        ammo: int,
        max_ammo: int,
        dungeon_level: int,
        xp: int,
        xp_next: int,
    ) -> None:
        """Update HUD values.

        Args:
            hp: Current hit points
            max_hp: Maximum hit points
            armor: Current armor value
            weapon_name: Name of equipped weapon
            ammo: Current ammo in weapon
            max_ammo: Maximum ammo capacity
            dungeon_level: Current dungeon level
            xp: Current experience points
            xp_next: XP needed for next level
        """
        self.hp = hp
        self.max_hp = max_hp
        self.armor = armor
        self.weapon_name = weapon_name
        self.ammo = ammo
        self.max_ammo = max_ammo
        self.dungeon_level = dungeon_level
        self.xp = xp
        self.xp_next = xp_next

    def get_hp_color(self) -> Tuple[int, int, int]:
        """Get color for HP display based on percentage.

        Returns:
            RGB color tuple (green -> yellow -> red as HP decreases)
        """
        from src.engine.constants import LIGHTGREEN, YELLOW, LIGHTRED, DARKRED

        hp_percent = self.hp / self.max_hp if self.max_hp > 0 else 0

        if hp_percent > 0.75:
            return LIGHTGREEN
        elif hp_percent > 0.5:
            return YELLOW
        elif hp_percent > 0.25:
            return LIGHTRED
        else:
            return DARKRED

    def get_hp_text(self) -> str:
        """Get formatted HP text.

        Returns:
            Formatted string like "HP: 100/100"
        """
        return f"HP: {self.hp}/{self.max_hp}"

    def get_armor_text(self) -> str:
        """Get formatted armor text.

        Returns:
            Formatted string like "Armor: 2"
        """
        return f"Armor: {self.armor}"

    def get_weapon_text(self) -> str:
        """Get formatted weapon text.

        Returns:
            Formatted string like "Pistol [8/8]"
        """
        return f"{self.weapon_name} [{self.ammo}/{self.max_ammo}]"

    def get_level_text(self) -> str:
        """Get formatted dungeon level text.

        Returns:
            Formatted string like "Lev: 1"
        """
        return f"Lev: {self.dungeon_level}"

    def get_xp_text(self) -> str:
        """Get formatted XP text.

        Returns:
            Formatted string like "XP: 0/100"
        """
        return f"XP: {self.xp}/{self.xp_next}"

    def format_status_line(self) -> str:
        """Format the main status line.

        Returns:
            Full status line with HP, Armor, Weapon
        """
        hp_text = self.get_hp_text()
        armor_text = self.get_armor_text()
        weapon_text = self.get_weapon_text()

        return f"{hp_text}  {armor_text}  {weapon_text}"

    def format_progress_line(self) -> str:
        """Format the progress line with level and XP.

        Returns:
            Full progress line with dungeon level and XP
        """
        level_text = self.get_level_text()
        xp_text = self.get_xp_text()

        return f"{level_text}  {xp_text}"

"""Inventory screen UI for browsing and managing items."""

from typing import TYPE_CHECKING, Optional

import tcod

if TYPE_CHECKING:
    from ..entities.item import Item
    from ..entities.player import Player


class InventoryScreen:
    """
    Full-screen inventory display matching DoomRL's inventory behavior.

    Displays:
    - Equipment section (weapon, armor, boots, prepared slots)
    - Inventory section (letter-indexed items a-z)
    - Action hints (drop, equip, use, close)
    """

    def __init__(self, player: "Player"):
        """
        Initialize inventory screen.

        Args:
            player: Player character
        """
        self.player = player
        self.selected_index: int = 0
        self.mode: str = "browse"  # browse, item_action

    def render(self, console: tcod.console.Console) -> None:
        """
        Render the inventory screen to console.

        Args:
            console: tcod console to render to
        """
        # Clear screen
        console.clear()

        # Title
        console.print(0, 0, "=== Inventory ===", fg=(255, 255, 255))

        # Equipment section
        y = 2
        console.print(0, y, "Equipment:", fg=(200, 200, 200))
        y += 1

        # Weapon
        weapon = self.player.equipment.get("weapon")
        if weapon:
            weapon_str = f"  Weapon: {weapon.name}"
            if weapon.ammo_current is not None and weapon.ammo_max > 0:
                weapon_str += f" [{weapon.ammo_current}/{weapon.ammo_max}]"
            console.print(0, y, weapon_str, fg=(255, 255, 255))
        else:
            console.print(0, y, "  Weapon: fists", fg=(128, 128, 128))
        y += 1

        # Armor
        armor = self.player.equipment.get("armor")
        if armor:
            armor_str = f"  Armor: {armor.name} ({armor.armor_value})"
            console.print(0, y, armor_str, fg=(255, 255, 255))
        else:
            console.print(0, y, "  Armor: none", fg=(128, 128, 128))
        y += 1

        # Boots
        boots = self.player.equipment.get("boots")
        if boots:
            boots_str = f"  Boots: {boots.name}"
            console.print(0, y, boots_str, fg=(255, 255, 255))
        else:
            console.print(0, y, "  Boots: none", fg=(128, 128, 128))
        y += 1

        # Prepared slots
        prepared1 = self.player.equipment.get("prepared1")
        if prepared1:
            console.print(0, y, f"  Prepared 1: {prepared1.name}", fg=(255, 255, 255))
        else:
            console.print(0, y, "  Prepared 1: none", fg=(128, 128, 128))
        y += 1

        prepared2 = self.player.equipment.get("prepared2")
        if prepared2:
            console.print(0, y, f"  Prepared 2: {prepared2.name}", fg=(255, 255, 255))
        else:
            console.print(0, y, "  Prepared 2: none", fg=(128, 128, 128))
        y += 1

        # Inventory section
        y += 1
        console.print(0, y, "Inventory:", fg=(200, 200, 200))
        y += 1

        # List inventory items with letter shortcuts
        if not self.player.inventory:
            console.print(2, y, "(empty)", fg=(128, 128, 128))
        else:
            for i, item in enumerate(self.player.inventory):
                if i >= 26:  # Max 26 items (a-z)
                    break

                letter = chr(ord("a") + i)
                item_str = f"  {letter}) {item.name}"

                # Add quantity for stackable items
                if item.stackable and item.stack_count > 1:
                    item_str += f" (x{item.stack_count})"

                # Add ammo info for ammo items
                if item.is_ammo():
                    item_str += f" (x{item.stack_count})"

                # Highlight selected item
                fg = (255, 255, 0) if i == self.selected_index else (255, 255, 255)
                bg = (50, 50, 50) if i == self.selected_index else (0, 0, 0)

                console.print(0, y, item_str, fg=fg, bg=bg)
                y += 1

        # Action hints at bottom
        bottom_y = console.height - 1
        hints = "[d]rop  [e]quip  [u]se  [ESC] close"
        console.print(0, bottom_y, hints, fg=(128, 128, 128))

    def handle_input(self, action: str) -> Optional[str]:
        """
        Handle input action and return result.

        Args:
            action: Action string (from input handler)

        Returns:
            Action result string, or None
        """
        # Navigation
        if action in ["move_n", "move_nw", "move_ne"]:
            if self.selected_index > 0:
                self.selected_index -= 1
            return None

        if action in ["move_s", "move_sw", "move_se"]:
            if self.selected_index < len(self.player.inventory) - 1:
                self.selected_index += 1
            return None

        # Letter key selection (a-z) - handled by caller
        if action.startswith("select_"):
            letter = action.split("_")[1]
            index = ord(letter) - ord("a")
            if 0 <= index < len(self.player.inventory):
                self.selected_index = index
            return None

        # Actions on selected item
        if action == "d" or action == "drop":
            return "drop"

        if action == "e" or action == "equip":
            return "equip"

        if action == "u" or action == "use":
            return "use"

        # Close inventory
        if action in ["quit", "cancel", "inventory"]:
            return "close"

        return None

    def get_selected_item(self) -> Optional["Item"]:
        """
        Get currently selected item.

        Returns:
            Selected item, or None
        """
        if 0 <= self.selected_index < len(self.player.inventory):
            return self.player.inventory[self.selected_index]
        return None

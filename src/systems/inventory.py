"""Inventory management system for pickup, drop, equip, unequip, and use."""

from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from ..entities.player import Player
    from ..entities.item import Item
    from ..map.level import Level
    from ..engine.hooks import HookSystem

from ..engine.constants import EquipSlot, ItemType


class InventorySystem:
    """
    Inventory and equipment management system.

    Handles:
    - Picking up items from the level
    - Dropping items to the level
    - Equipping and unequipping items
    - Using consumables
    - Ammo stacking
    """

    def pickup_item(
        self,
        player: 'Player',
        level: 'Level',
        hooks: 'HookSystem',
        item: Optional['Item'] = None
    ) -> Optional['Item']:
        """
        Pick up an item from the player's position.

        Args:
            player: Player character
            level: Current level
            hooks: Hook system for event dispatch
            item: Specific item to pick up (if None, pick from ground)

        Returns:
            Picked up item, or None
        """
        from ..engine.hooks import HookType

        # Get items at player position
        px, py = player.position
        items_here = level.cells[px][py].items

        if not items_here:
            # Add message: no items here
            return None

        # If no specific item, pick first one (or let UI handle selection)
        if item is None:
            if len(items_here) == 1:
                item = items_here[0]
            else:
                # Multiple items - return None to let UI handle selection
                return None

        # Dispatch ON_PICKUP_CHECK hook
        hooks.dispatch(HookType.ON_PICKUP_CHECK, player, item)

        # Check if ammo and player has same type - stack it
        if item.is_ammo():
            stacked = self._try_stack_ammo(player, item)
            if stacked:
                # Remove from level
                level.remove_item(item)
                # Dispatch ON_PICKUP hook
                hooks.dispatch(HookType.ON_PICKUP, player, item)
                return item

        # Add to inventory
        player.add_to_inventory(item)

        # Remove from level
        level.remove_item(item)

        # Dispatch ON_PICKUP hook
        hooks.dispatch(HookType.ON_PICKUP, player, item)

        return item

    def drop_item(
        self,
        player: 'Player',
        item: 'Item',
        level: 'Level',
        hooks: 'HookSystem'
    ) -> bool:
        """
        Drop item from inventory to current position.

        Args:
            player: Player character
            item: Item to drop
            level: Current level
            hooks: Hook system for event dispatch

        Returns:
            True if dropped successfully
        """
        from ..engine.hooks import HookType

        # If item is equipped, unequip first
        if self._is_equipped(player, item):
            slot = self._get_equipped_slot(player, item)
            if slot is not None:
                self.unequip_item(player, slot, hooks)

        # Remove from inventory
        if not player.remove_from_inventory(item):
            return False

        # Place on level at player position
        px, py = player.position
        level.add_item(item, px, py)

        # Dispatch ON_DROP hook
        hooks.dispatch(HookType.ON_DROP, player, item)

        return True

    def equip_item(
        self,
        player: 'Player',
        item: 'Item',
        hooks: 'HookSystem'
    ) -> bool:
        """
        Equip item from inventory to appropriate slot.

        Args:
            player: Player character
            item: Item to equip
            hooks: Hook system for event dispatch

        Returns:
            True if equipped successfully
        """
        from ..engine.hooks import HookType

        # Determine slot from item type
        slot = self._item_type_to_slot(item)
        if slot is None:
            return False

        # Get slot name
        slot_name = player._slot_to_name(slot)

        # If slot already occupied, unequip current item first
        if player.equipment.get(slot_name) is not None:
            self.unequip_item(player, slot, hooks)

        # Remove from inventory
        if item in player.inventory:
            player.remove_from_inventory(item)

        # Equip to slot
        player.equipment[slot_name] = item

        # Dispatch ON_EQUIP hook
        hooks.dispatch(HookType.ON_EQUIP, player, item)

        return True

    def unequip_item(
        self,
        player: 'Player',
        slot: EquipSlot,
        hooks: 'HookSystem'
    ) -> Optional['Item']:
        """
        Unequip item from slot and return to inventory.

        Args:
            player: Player character
            slot: Equipment slot to unequip
            hooks: Hook system for event dispatch

        Returns:
            Unequipped item, or None
        """
        slot_name = player._slot_to_name(slot)
        item = player.equipment.get(slot_name)

        if item is None:
            return None

        # Remove from slot
        player.equipment[slot_name] = None

        # Add to inventory
        player.add_to_inventory(item)

        return item

    def use_item(
        self,
        player: 'Player',
        item: 'Item',
        hooks: 'HookSystem'
    ) -> bool:
        """
        Use a consumable item.

        Args:
            player: Player character
            item: Item to use
            hooks: Hook system for event dispatch

        Returns:
            True if used successfully
        """
        from ..engine.hooks import HookType

        if not item.is_consumable():
            return False

        # Handle consumable effects
        used = False

        # Small health: restore 15 HP
        if 'small_health' in item.prototype_id or 'medikit' in item.prototype_id:
            heal_amount = 15
            old_hp = player.hp
            player.hp = min(player.max_hp, player.hp + heal_amount)
            actual_heal = player.hp - old_hp
            if actual_heal > 0:
                used = True

        # Large health: restore 40 HP
        elif 'large_health' in item.prototype_id:
            heal_amount = 40
            old_hp = player.hp
            player.hp = min(player.max_hp, player.hp + heal_amount)
            actual_heal = player.hp - old_hp
            if actual_heal > 0:
                used = True

        if used:
            # Dispatch ON_USE hook
            hooks.dispatch(HookType.ON_USE, player, item)

            # Remove from inventory
            player.remove_from_inventory(item)

        return used

    # Helper methods

    def _try_stack_ammo(self, player: 'Player', ammo_item: 'Item') -> bool:
        """
        Try to stack ammo with existing ammo in inventory.

        Args:
            player: Player character
            ammo_item: Ammo item to stack

        Returns:
            True if stacked successfully
        """
        for inv_item in player.inventory:
            if inv_item.prototype_id == ammo_item.prototype_id and inv_item.is_ammo():
                # Stack the ammo
                inv_item.stack_count += ammo_item.stack_count
                return True

        # No matching ammo found, add as new item
        player.add_to_inventory(ammo_item)
        return True

    def _is_equipped(self, player: 'Player', item: 'Item') -> bool:
        """Check if item is currently equipped."""
        for slot_item in player.equipment.values():
            if slot_item is item:
                return True
        return False

    def _get_equipped_slot(self, player: 'Player', item: 'Item') -> Optional[EquipSlot]:
        """Get the slot where item is equipped."""
        slot_map = {
            'weapon': EquipSlot.WEAPON,
            'armor': EquipSlot.ARMOR,
            'boots': EquipSlot.BOOTS,
            'prepared1': EquipSlot.PREPARED1,
            'prepared2': EquipSlot.PREPARED2,
        }
        for slot_name, slot_item in player.equipment.items():
            if slot_item is item:
                return slot_map.get(slot_name)
        return None

    def _item_type_to_slot(self, item: 'Item') -> Optional[EquipSlot]:
        """
        Determine equipment slot from item type.

        Args:
            item: Item to check

        Returns:
            Appropriate EquipSlot, or None
        """
        if item.item_type in (ItemType.RANGED, ItemType.MELEE):
            return EquipSlot.WEAPON
        elif item.item_type == ItemType.ARMOR:
            return EquipSlot.ARMOR
        elif item.item_type == ItemType.BOOTS:
            return EquipSlot.BOOTS

        return None

"""Death mortem report generator.

Generates the death report matching original DoomRL mortem format:
player info, cause of death, statistics, equipment, inventory, kills.
"""

from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, TYPE_CHECKING

if TYPE_CHECKING:
    from ..entities.player import Player
    from ..entities.being import Being


class MortemGenerator:
    """
    Generates death reports matching original DoomRL mortem format.

    The mortem tells the story of the run: who died, how, where,
    what they carried, and what they killed.
    """

    def generate_mortem(
        self,
        player: 'Player',
        cause_of_death: str,
        killer: Optional['Being'],
        level_number: int,
        turn_count: int,
    ) -> str:
        """
        Generate full mortem report text.

        Args:
            player: Player who died
            cause_of_death: Death cause string
            killer: Being that killed the player (if any)
            level_number: Dungeon level where death occurred
            turn_count: Total turns survived

        Returns:
            Formatted mortem report string
        """
        location = self.get_location_name(level_number)
        score = self.calculate_score(player)
        total_kills = sum(player.kills.values())

        lines = []
        lines.append("  DoomRL (Python Port) mortem")
        lines.append("")
        lines.append(f"  {player.name}, level {player.player_level} Marine,")
        lines.append(f"  {cause_of_death}")
        lines.append(f"  on level {level_number} of {location}.")
        lines.append("")
        lines.append(f"  He survived {turn_count} turns and scored {score} points.")
        lines.append(f"  He played for {self._format_play_time(turn_count)}.")
        lines.append("")
        lines.append(f"  He killed {total_kills} enemies.")
        lines.append("")

        # Statistics
        lines.append("  -- Statistics --")
        lines.append("")
        lines.append(f"  Health: {player.hp}/{player.max_hp}")
        lines.append(f"  Experience: {player.experience}/{player.xp_for_next_level()} (level {player.player_level})")
        lines.append(f"  Deepest level: {player.deepest_level}")
        lines.append(f"  Damage dealt: {player.damage_dealt}")
        lines.append(f"  Damage taken: {player.damage_taken}")
        lines.append("")

        # Equipment
        lines.append("  -- Equipment --")
        lines.append("")
        weapon = player.equipment.get('weapon')
        armor = player.equipment.get('armor')
        boots = player.equipment.get('boots')
        lines.append(f"  Weapon: {self._format_weapon(weapon)}")
        lines.append(f"  Armor:  {self._format_armor(armor)}")
        lines.append(f"  Boots:  {self._format_item(boots)}")
        lines.append("")

        # Inventory
        lines.append("  -- Inventory --")
        lines.append("")
        if player.inventory:
            for i, item in enumerate(player.inventory):
                letter = chr(ord('a') + i)
                lines.append(f"  {letter}. {self._format_inventory_item(item)}")
        else:
            lines.append("  (empty)")
        lines.append("")

        # Kills
        lines.append("  -- Kills --")
        lines.append("")
        if player.kills:
            # Sort kills by count (highest first)
            sorted_kills = sorted(player.kills.items(), key=lambda x: x[1], reverse=True)
            for monster_id, count in sorted_kills:
                name = monster_id.replace('_', ' ')
                lines.append(f"  {count} {name}")
        else:
            lines.append("  (no kills)")
        lines.append("")

        # Cause of death
        lines.append("  -- Cause of Death --")
        lines.append("")
        lines.append(f"  {cause_of_death}")
        lines.append("")

        return "\n".join(lines)

    def generate_cause_of_death(
        self,
        player: 'Player',
        killer: Optional['Being'],
        damage_type: Optional[str] = None,
    ) -> str:
        """
        Create human-readable death cause string.

        Args:
            player: Player who died
            killer: Being that killed the player
            damage_type: Type of damage that killed

        Returns:
            Death cause string
        """
        if killer is None:
            if damage_type == 'fire':
                return "burned to death"
            elif damage_type == 'acid':
                return "melted in acid"
            elif damage_type == 'explosion':
                return "killed by an explosion"
            return "died of unknown causes"

        return f"killed by a {killer.name}"

    def calculate_score(self, player: 'Player') -> int:
        """
        Calculate final score.

        Simple formula for Phase 1:
        sum(kills * xp_value_estimate) + deepest_level * 100

        Args:
            player: Player to score

        Returns:
            Final score
        """
        # Base score from kills (use kill count * 10 as estimate)
        kill_score = sum(count * 10 for count in player.kills.values())
        # Depth bonus
        depth_bonus = player.deepest_level * 100
        # XP bonus
        xp_bonus = player.experience
        return kill_score + depth_bonus + xp_bonus

    def get_location_name(self, level_number: int) -> str:
        """
        Get location name for a dungeon level.

        Args:
            level_number: Dungeon level (1-25)

        Returns:
            Location name string
        """
        if 1 <= level_number <= 8:
            return "the Phobos base"
        elif 9 <= level_number <= 16:
            return "Deimos base"
        elif 17 <= level_number <= 24:
            return "Hell"
        elif level_number == 25:
            return "the final level of Hell"
        return "the dungeon"

    def save_mortem_file(self, mortem_text: str, player_name: str) -> Path:
        """
        Save mortem report to file.

        Args:
            mortem_text: Full mortem text
            player_name: Player name for filename

        Returns:
            Path to saved mortem file
        """
        mortem_dir = Path("mortem")
        mortem_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = "".join(c for c in player_name if c.isalnum() or c in '-_')
        filename = f"{safe_name}_{timestamp}.txt"
        filepath = mortem_dir / filename

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(mortem_text)

        return filepath

    # --- Formatting helpers ---

    @staticmethod
    def _format_weapon(weapon) -> str:
        """Format weapon for display."""
        if weapon is None:
            return "Fists"
        ammo_str = ""
        if weapon.ammo_max > 0:
            ammo_str = f" [{weapon.ammo_current}/{weapon.ammo_max}]"
        return f"{weapon.name}{ammo_str}"

    @staticmethod
    def _format_armor(armor) -> str:
        """Format armor for display."""
        if armor is None:
            return "None"
        durability_str = ""
        if armor.armor_max_durability > 0:
            durability_str = f" [{armor.armor_durability}/{armor.armor_max_durability}]"
        return f"{armor.name}{durability_str}"

    @staticmethod
    def _format_item(item) -> str:
        """Format a generic item for display."""
        if item is None:
            return "None"
        return item.name

    @staticmethod
    def _format_inventory_item(item) -> str:
        """Format an inventory item with stack count."""
        if item.stackable and item.stack_count > 1:
            return f"{item.name} (x{item.stack_count})"
        return item.name

    @staticmethod
    def _format_play_time(turn_count: int) -> str:
        """Estimate play time from turn count."""
        # Rough estimate: ~2 seconds per turn
        total_seconds = turn_count * 2
        minutes = total_seconds // 60
        seconds = total_seconds % 60
        if minutes > 60:
            hours = minutes // 60
            minutes = minutes % 60
            return f"{hours}h {minutes}m {seconds}s"
        return f"{minutes}m {seconds}s"

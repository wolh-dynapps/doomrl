"""Main game controller and entry point."""

import sys
from pathlib import Path
from typing import Optional
import tcod
import tcod.event

from src.engine.state_machine import GameStateMachine
from src.engine.hooks import HookSystem
from src.engine.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, TITLE,
    WHITE, BLACK, YELLOW, LIGHTGREEN, LIGHTRED, LIGHTGRAY,
)
from src.config.settings import load_settings
from src.config.keybindings import Keybindings
from src.data.registry import DataRegistry
from src.entities.player import Player
from src.map.level import Level
from src.systems.combat import CombatSystem
from src.systems.scheduler import TurnScheduler
from src.systems.inventory import InventorySystem
from src.systems.level_manager import LevelManager
from src.systems.ai import MonsterAI
from src.ui.input_handler import InputHandler, InputMode, CommandType, GameCommand
from src.ui.renderer import Renderer
from src.ui.messages import MessageLog
from src.ui.hud import HUD
from src.ui.menu import MainMenu, NameEntry


class Game:
    """
    Main game controller (equivalent to TDRL in original Pascal).

    Manages the game loop, state machine, hook system, and tcod rendering context.
    Wires all subsystems together for a complete game flow.
    """

    def __init__(self):
        """Initialize the game."""
        self.settings = load_settings()
        self.state_machine = GameStateMachine()
        self.hooks = HookSystem(debug_trace=False)

        # Data
        self.registry = DataRegistry()
        self.registry.load_all(Path('data'))

        # UI components
        self.keybindings = Keybindings(Path('data/keybindings.yaml'))
        self.input_handler = InputHandler(self.keybindings)
        self.message_log = MessageLog(visible_lines=3)
        self.hud = HUD()
        self.main_menu = MainMenu()
        self.name_entry = NameEntry()

        # Game state
        self.player: Optional[Player] = None
        self.level: Optional[Level] = None
        self.combat: Optional[CombatSystem] = None
        self.scheduler: Optional[TurnScheduler] = None
        self.inventory_system = InventorySystem()
        self.level_manager = LevelManager(registry=self.registry, hooks=self.hooks)
        self.ai: Optional[MonsterAI] = None
        self.turn_count: int = 0

        # UI state
        self.game_state: str = "menu"  # menu, name_entry, playing, inventory, targeting, finished
        self.targeting: Optional['TargetingSystem'] = None
        self.confirmation: Optional['ConfirmationPrompt'] = None

        # Initialize tcod context
        self._init_tcod()

        # Game running flag
        self.running = True

    def _init_tcod(self):
        """Initialize tcod rendering context."""
        tileset = self._load_tileset()
        self.context = tcod.context.new(
            columns=SCREEN_WIDTH,
            rows=SCREEN_HEIGHT,
            tileset=tileset,
            title=TITLE,
            vsync=self.settings.vsync,
        )
        self.console = tcod.console.Console(SCREEN_WIDTH, SCREEN_HEIGHT, order="F")
        self.renderer = Renderer(self.console)

    def _load_tileset(self) -> tcod.tileset.Tileset:
        """Load the game tileset."""
        if self.settings.font_path:
            font_path = Path(self.settings.font_path)
            if font_path.exists():
                try:
                    return tcod.tileset.load_tilesheet(
                        str(font_path),
                        columns=16, rows=16,
                        charmap=tcod.tileset.CHARMAP_CP437,
                    )
                except Exception:
                    pass

        default_font = Path("data/fonts/terminal16x16_gs_ro.png")
        if default_font.exists():
            try:
                return tcod.tileset.load_tilesheet(
                    str(default_font),
                    columns=16, rows=16,
                    charmap=tcod.tileset.CHARMAP_CP437,
                )
            except Exception:
                pass

        return tcod.tileset.load_tilesheet(
            tcod.tileset.CHARMAP_CP437,
            columns=32, rows=8,
            charmap=tcod.tileset.CHARMAP_CP437,
        )

    def run(self):
        """Main game loop."""
        self.state_machine.initialize()

        while self.running:
            self.console.clear()
            self._render()
            self.context.present(self.console)

            for event in tcod.event.wait():
                self.context.convert_event(event)
                self._handle_event(event)

    def _render(self):
        """Render current game state."""
        if self.game_state == "menu":
            self._render_menu()
        elif self.game_state == "name_entry":
            self._render_name_entry()
        elif self.game_state == "playing":
            self._render_playing()
        elif self.game_state == "inventory":
            self._render_inventory()
        elif self.game_state == "targeting":
            self._render_playing()
            self._render_targeting_overlay()
        elif self.game_state == "finished":
            self._render_finished()

        # Render confirmation overlay on top if active
        if self.confirmation is not None:
            self._render_confirmation()

    def _handle_event(self, event: tcod.event.Event):
        """Handle tcod events."""
        if isinstance(event, tcod.event.Quit):
            self.running = False
            return

        # Confirmation prompt takes priority
        if self.confirmation is not None:
            self._handle_confirmation_input(event)
            return

        if self.game_state == "menu":
            self._handle_menu_input(event)
        elif self.game_state == "name_entry":
            self._handle_name_entry_input(event)
        elif self.game_state == "playing":
            self._handle_playing_input(event)
        elif self.game_state == "inventory":
            self._handle_inventory_input(event)
        elif self.game_state == "targeting":
            self._handle_targeting_input(event)
        elif self.game_state == "finished":
            self._handle_finished_input(event)

    # --- Menu ---

    def _render_menu(self):
        """Render main menu."""
        art = self.main_menu.get_ascii_art()
        for i, line in enumerate(art):
            self.console.print(
                SCREEN_WIDTH // 2, 3 + i, line,
                fg=LIGHTRED, alignment=tcod.libtcodpy.CENTER,
            )

        items = self.main_menu.items
        for i, item in enumerate(items):
            color = YELLOW if i == self.main_menu.selected_index else LIGHTGRAY
            self.console.print(
                SCREEN_WIDTH // 2, 12 + i * 2, item.text,
                fg=color, alignment=tcod.libtcodpy.CENTER,
            )

    def _handle_menu_input(self, event: tcod.event.Event):
        """Handle menu input."""
        if not isinstance(event, tcod.event.KeyDown):
            return

        self.input_handler.set_mode(InputMode.MENU)
        cmd = self.input_handler.handle_event(event)
        if cmd is None:
            # Direct key handling for menu
            if event.sym == tcod.event.KeySym.n:
                self.game_state = "name_entry"
                self.name_entry.clear()
                return
            if event.sym == tcod.event.KeySym.q:
                self.running = False
                return
            return

        if cmd.type == CommandType.CURSOR_MOVE:
            if cmd.direction and cmd.direction[1] < 0:
                self.main_menu.move_up()
            elif cmd.direction and cmd.direction[1] > 0:
                self.main_menu.move_down()
        elif cmd.type == CommandType.CONFIRM:
            idx = self.main_menu.selected_index
            if idx == 0:  # New Game
                self.game_state = "name_entry"
                self.name_entry.clear()
            elif idx == 2:  # Quit
                self.running = False

    # --- Name Entry ---

    def _render_name_entry(self):
        """Render name entry screen."""
        self.console.print(
            SCREEN_WIDTH // 2, 8, "Enter your name, Marine:",
            fg=WHITE, alignment=tcod.libtcodpy.CENTER,
        )

        name_display = self.name_entry.name + "_"
        self.console.print(
            SCREEN_WIDTH // 2, 12, name_display,
            fg=YELLOW, alignment=tcod.libtcodpy.CENTER,
        )

        self.console.print(
            SCREEN_WIDTH // 2, 16, "Press ENTER to confirm, ESC to cancel",
            fg=LIGHTGRAY, alignment=tcod.libtcodpy.CENTER,
        )

    def _handle_name_entry_input(self, event: tcod.event.Event):
        """Handle name entry input."""
        self.input_handler.set_mode(InputMode.NAME_ENTRY)
        cmd = self.input_handler.handle_event(event)

        if cmd is None:
            return

        if cmd.type == CommandType.TEXT_INPUT and cmd.text:
            self.name_entry.add_char(cmd.text)
        elif cmd.type == CommandType.TEXT_BACKSPACE:
            self.name_entry.backspace()
        elif cmd.type == CommandType.CONFIRM:
            self._start_new_game(self.name_entry.get_name())
        elif cmd.type == CommandType.CANCEL:
            self.game_state = "menu"

    # --- New Game ---

    def _start_new_game(self, player_name: str):
        """Start a new game with the given player name."""
        self.player = Player(
            prototype_id='player',
            name=player_name,
            sprite_char='@',
            sprite_color=WHITE,
            hp=50,
            max_hp=50,
            armor=0,
            to_hit=0,
            accuracy=0,
            speed=100,
        )

        # Start the game
        self.level = self.level_manager.start_new_game(self.player)

        # Create subsystems that need the level
        self.combat = CombatSystem(self.hooks, self.level)
        self.ai = MonsterAI(self.level, combat_system=self.combat)
        self.scheduler = TurnScheduler()
        self.scheduler.reset(self.level, self.player)

        # Add level entry message
        msg = self.level_manager.get_level_message(1)
        self.message_log.add(msg, LIGHTGREEN)

        # Switch to playing
        self.game_state = "playing"
        self.input_handler.set_mode(InputMode.PLAYING)
        self.turn_count = 0

    # --- Playing ---

    def _render_playing(self):
        """Render the playing state (map, entities, HUD, messages)."""
        if self.level is None or self.player is None:
            return

        # Render map at y=1 (row 0 is for messages)
        self.renderer.render_all(self.level, self.player, map_x=0, map_y=1)

        # Render messages at row 0
        visible_msgs = self.message_log.get_visible_messages()
        for i, msg in enumerate(visible_msgs[-1:]):  # Show latest message on row 0
            self.console.print(0, 0, msg.text, fg=msg.color)

        # Render HUD at bottom 2 rows
        self._update_hud()
        status = self.hud.format_status_line()
        progress = self.hud.format_progress_line()
        self.console.print(0, 23, status, fg=self.hud.get_hp_color())
        self.console.print(0, 24, progress, fg=LIGHTGRAY)

        # More prompt
        if self.message_log.needs_more_prompt():
            self.console.print(70, 0, "--MORE--", fg=YELLOW)

    def _update_hud(self):
        """Update HUD with current player stats."""
        if self.player is None:
            return

        weapon = self.player.get_equipped_weapon()
        weapon_name = weapon.name if weapon else "Fists"
        ammo = weapon.ammo_current if weapon else 0
        max_ammo = weapon.ammo_max if weapon else 0
        armor_item = self.player.get_equipped_armor()
        armor_val = armor_item.armor_value if armor_item else self.player.armor

        self.hud.update(
            hp=self.player.hp,
            max_hp=self.player.max_hp,
            armor=armor_val,
            weapon_name=weapon_name,
            ammo=ammo,
            max_ammo=max_ammo,
            dungeon_level=self.level_manager.current_level_number,
            xp=self.player.experience,
            xp_next=self.player.xp_for_next_level(),
        )

    def _handle_playing_input(self, event: tcod.event.Event):
        """Handle input in playing state."""
        if not isinstance(event, tcod.event.KeyDown):
            return

        # Handle "more" prompt first
        if self.message_log.needs_more_prompt():
            self.message_log.acknowledge_more()
            return

        self.input_handler.set_mode(InputMode.PLAYING)
        cmd = self.input_handler.handle_event(event)
        if cmd is None:
            return

        player_acted = False

        if cmd.type == CommandType.MOVE and cmd.direction:
            player_acted = self._handle_move(cmd.direction)
        elif cmd.type == CommandType.WAIT:
            player_acted = True
        elif cmd.type == CommandType.FIRE:
            self._enter_targeting()
        elif cmd.type == CommandType.RELOAD:
            player_acted = self._handle_reload()
        elif cmd.type == CommandType.PICKUP:
            player_acted = self._handle_pickup()
        elif cmd.type == CommandType.INVENTORY:
            self.game_state = "inventory"
            self.input_handler.set_mode(InputMode.INVENTORY)
        elif cmd.type == CommandType.USE:
            player_acted = self._handle_stairs()
        elif cmd.type == CommandType.MAIN_MENU:
            from src.ui.confirm import ConfirmationPrompt
            self.confirmation = ConfirmationPrompt("Save and quit? [y/n]")
            self.confirmation.callback = self._save_and_quit

        # After player action, run monster turns
        if player_acted:
            self._process_monster_turns()
            self._post_turn()

    def _handle_move(self, direction: tuple) -> bool:
        """Handle player movement with bump-attack and door interaction."""
        if self.player is None or self.level is None:
            return False

        dx, dy = direction
        px, py = self.player.position
        nx, ny = px + dx, py + dy

        # Bounds check
        if not (0 <= nx < self.level.width and 0 <= ny < self.level.height):
            return False

        # Check for being at target — bump attack
        target = self.level.get_being_at(nx, ny)
        if target is not None and target is not self.player and not target.dead:
            if self.combat:
                weapon = self.player.get_equipped_weapon()
                if weapon and weapon.item_type.name == 'MELEE':
                    self.combat.melee_attack(self.player, target, weapon)
                else:
                    self.combat.melee_attack(self.player, target)
                self.message_log.add(
                    f"You attack the {target.name}!",
                    LIGHTRED
                )
                if target.dead:
                    self.message_log.add(
                        f"The {target.name} dies!",
                        LIGHTGREEN
                    )
                    self.level.remove_being(target)
                    if self.scheduler:
                        self.scheduler.remove_being(target)
            return True

        # Check for closed door — open it
        cell = self.level.get_cell(nx, ny)
        if cell.cell_type == 'door':
            self.level.set_cell(nx, ny, 'open_door')
            self.level.rebuild_arrays()
            self.message_log.add("You open the door.", LIGHTGRAY)
            return True

        # Check walkability
        if not self.level.walkable[nx, ny]:
            return False

        # Move player
        self.level.remove_being(self.player)
        self.level.add_being(self.player, nx, ny)
        self.player.position = (nx, ny)

        return True

    def _handle_reload(self) -> bool:
        """Handle reload command."""
        if self.player is None or self.combat is None:
            return False

        weapon = self.player.get_equipped_weapon()
        if weapon is None:
            self.message_log.add("You have no weapon to reload.", LIGHTGRAY)
            return False

        if weapon.ammo_current >= weapon.ammo_max:
            self.message_log.add("Weapon is already fully loaded.", LIGHTGRAY)
            return False

        success = self.combat.reload_weapon(self.player, weapon)
        if success:
            self.message_log.add(
                f"You reload the {weapon.name}. [{weapon.ammo_current}/{weapon.ammo_max}]",
                LIGHTGRAY
            )
            return True
        else:
            self.message_log.add("No ammo available.", LIGHTGRAY)
            return False

    def _handle_pickup(self) -> bool:
        """Handle item pickup."""
        if self.player is None or self.level is None:
            return False

        item = self.inventory_system.pickup_item(self.player, self.level, self.hooks)
        if item:
            self.message_log.add(f"You pick up the {item.name}.", LIGHTGREEN)
            return True
        else:
            self.message_log.add("There is nothing to pick up here.", LIGHTGRAY)
            return False

    def _handle_stairs(self) -> bool:
        """Handle stair descent."""
        if self.player is None or self.level is None:
            return False

        # Check if on stairs
        if self.level.stairs_down_pos is None:
            return False

        px, py = self.player.position
        sx, sy = self.level.stairs_down_pos
        if px != sx or py != sy:
            self.message_log.add("There are no stairs here.", LIGHTGRAY)
            return False

        new_level = self.level_manager.descend_stairs(self.player)
        if new_level is None:
            return False

        # Update references
        self.level = new_level
        if self.combat:
            self.combat.level = new_level
        if self.ai:
            self.ai.level = new_level
        if self.scheduler:
            self.scheduler.reset(new_level, self.player)

        # Add level message
        msg = self.level_manager.get_level_message(self.level_manager.current_level_number)
        self.message_log.add(msg, LIGHTGREEN)

        return True

    def _process_monster_turns(self):
        """Process all monster actions after player turn."""
        if self.level is None or self.player is None or self.ai is None:
            return

        for being in list(self.level.beings):
            if being is self.player or being.dead:
                continue
            self.ai.take_turn(being, self.player)

            # Check if player died
            if self.player.hp <= 0:
                self._handle_player_death(being)
                return

    def _post_turn(self):
        """Post-turn cleanup: update FOV, check player death, increment turn."""
        if self.player is None or self.level is None:
            return

        # Update FOV
        self.level.update_fov(self.player.position)

        # Increment turn
        self.turn_count += 1
        self.player.turns_played += 1

        # Remove dead beings
        dead_beings = [b for b in self.level.beings if b.dead and b is not self.player]
        for b in dead_beings:
            self.level.remove_being(b)
            if self.scheduler:
                self.scheduler.remove_being(b)

    def _handle_player_death(self, killer=None):
        """Handle player death."""
        killer_name = killer.name if killer else "unknown"
        self.message_log.add(
            f"You were killed by a {killer_name}!",
            LIGHTRED
        )
        self.game_state = "finished"

    def _save_and_quit(self):
        """Save and quit callback."""
        self.running = False

    # --- Targeting ---

    def _enter_targeting(self):
        """Enter targeting mode for ranged combat."""
        if self.player is None or self.level is None:
            return

        from src.ui.targeting import TargetingSystem
        self.targeting = TargetingSystem()
        self.targeting.start_targeting(self.player, self.level)

        if not self.targeting.active:
            self.message_log.add("No targets visible.", LIGHTGRAY)
            self.targeting = None
            return

        self.game_state = "targeting"
        self.input_handler.set_mode(InputMode.TARGETING)

    def _render_targeting_overlay(self):
        """Render targeting line and info."""
        if self.targeting is None or not self.targeting.active:
            return

        self.targeting.render(self.console)

    def _handle_targeting_input(self, event: tcod.event.Event):
        """Handle targeting mode input."""
        if not isinstance(event, tcod.event.KeyDown):
            return

        self.input_handler.set_mode(InputMode.TARGETING)
        cmd = self.input_handler.handle_event(event)
        if cmd is None:
            return

        if cmd.type == CommandType.CONFIRM:
            # Fire at current target
            if self.targeting and self.player and self.combat:
                fired = self.targeting.fire(self.player, self.combat)
                if fired:
                    self.message_log.add("You fire!", LIGHTGRAY)
                    self._process_monster_turns()
                    self._post_turn()
            self.targeting = None
            self.game_state = "playing"
            self.input_handler.set_mode(InputMode.PLAYING)
        elif cmd.type == CommandType.CANCEL:
            self.targeting = None
            self.game_state = "playing"
            self.input_handler.set_mode(InputMode.PLAYING)
        elif cmd.type == CommandType.CURSOR_MOVE:
            # Tab / cycle targets — use direction to cycle
            if self.targeting:
                self.targeting.cycle_target()

    # --- Inventory ---

    def _render_inventory(self):
        """Render inventory screen."""
        if self.player is None:
            return

        from src.ui.inventory_screen import InventoryScreen
        screen = InventoryScreen(self.player)
        screen.render(self.console)

    def _handle_inventory_input(self, event: tcod.event.Event):
        """Handle inventory input."""
        if not isinstance(event, tcod.event.KeyDown):
            return

        self.input_handler.set_mode(InputMode.INVENTORY)
        cmd = self.input_handler.handle_event(event)
        if cmd is None:
            return

        if cmd.type == CommandType.CANCEL:
            self.game_state = "playing"
            self.input_handler.set_mode(InputMode.PLAYING)
        elif cmd.type == CommandType.SELECT and cmd.item_index is not None:
            if self.player and 0 <= cmd.item_index < len(self.player.inventory):
                item = self.player.inventory[cmd.item_index]
                # Simple: try to equip or use
                if item.is_weapon() or item.is_armor():
                    self.inventory_system.equip_item(self.player, item, self.hooks)
                    self.message_log.add(f"You equip the {item.name}.", LIGHTGRAY)
                elif item.is_consumable():
                    used = self.inventory_system.use_item(self.player, item, self.hooks)
                    if used:
                        self.message_log.add(f"You use the {item.name}.", LIGHTGREEN)

    # --- Confirmation ---

    def _render_confirmation(self):
        """Render confirmation prompt overlay."""
        if self.confirmation is None:
            return

        self.console.print(
            SCREEN_WIDTH // 2, SCREEN_HEIGHT - 1,
            self.confirmation.message,
            fg=YELLOW, alignment=tcod.libtcodpy.CENTER,
        )

    def _handle_confirmation_input(self, event: tcod.event.Event):
        """Handle confirmation prompt input."""
        if not isinstance(event, tcod.event.KeyDown):
            return

        if self.confirmation is None:
            return

        result = self.confirmation.handle_input(event.sym)
        if result is True:
            if self.confirmation.callback:
                self.confirmation.callback()
            self.confirmation = None
        elif result is False:
            self.confirmation = None

    # --- Finished ---

    def _render_finished(self):
        """Render game over screen."""
        self.console.print(
            SCREEN_WIDTH // 2, 8, "GAME OVER",
            fg=LIGHTRED, alignment=tcod.libtcodpy.CENTER,
        )

        if self.player:
            self.console.print(
                SCREEN_WIDTH // 2, 12,
                f"{self.player.name} died on level {self.level_manager.current_level_number}",
                fg=WHITE, alignment=tcod.libtcodpy.CENTER,
            )
            self.console.print(
                SCREEN_WIDTH // 2, 14,
                f"Turns: {self.player.turns_played}  Kills: {sum(self.player.kills.values())}",
                fg=LIGHTGRAY, alignment=tcod.libtcodpy.CENTER,
            )

        self.console.print(
            SCREEN_WIDTH // 2, 18, "Press any key to return to menu",
            fg=LIGHTGRAY, alignment=tcod.libtcodpy.CENTER,
        )

    def _handle_finished_input(self, event: tcod.event.Event):
        """Handle game over input."""
        if isinstance(event, tcod.event.KeyDown):
            self.game_state = "menu"
            self.player = None
            self.level = None


def main():
    """Entry point for the game."""
    try:
        game = Game()
        game.run()
    except Exception as e:
        print(f"Fatal error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

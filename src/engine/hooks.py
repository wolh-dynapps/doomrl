"""Hook system for event dispatch and game logic chaining."""

from enum import IntEnum
from typing import Callable, Dict, List, Any, Optional
from collections import defaultdict


class HookType(IntEnum):
    """
    All game hook types. Based on original drlhooks.pas.
    Phase 1 focuses on critical hooks; others are placeholders for future phases.
    """
    # Entity lifecycle
    ON_CREATE = 0
    ON_ACTION = 1
    ON_MOVE = 2
    ON_MOVE_POST = 3
    ON_DIE = 4
    ON_DIE_CHECK = 5
    ON_RESPAWN = 6

    # Item interactions
    ON_PICKUP = 7
    ON_PICKUP_CHECK = 8
    ON_USE = 9
    ON_DROP = 10
    ON_EQUIP = 11

    # Level events
    ON_ENTER = 12
    ON_ENTER_LEVEL = 13
    ON_EXIT_LEVEL = 14
    ON_GENERATE = 15
    ON_TICK = 16
    ON_GENERATE_BEING = 17
    ON_GENERATE_ITEM = 18

    # Combat
    ON_KILL = 19
    ON_KILL_CHECK = 20
    ON_ATTACK = 21
    ON_ATTACK_CHECK = 22
    ON_DEFEND = 23
    ON_DEFEND_CHECK = 24
    ON_KNOCKBACK = 25
    ON_MISS = 26
    ON_CRITICAL = 27
    ON_CRITICAL_CHECK = 28

    # Weapons
    ON_FIRE = 29
    ON_FIRE_CHECK = 30
    ON_ALT_FIRE = 31
    ON_ALT_FIRE_CHECK = 32
    ON_RELOAD = 33
    ON_RELOAD_CHECK = 34
    ON_EMPTY = 35

    # Hit resolution
    ON_HIT = 36
    ON_HIT_BEING = 37
    ON_HIT_LEVEL = 38
    ON_HIT_ITEM = 39
    ON_PRE_HIT = 40
    ON_POST_HIT = 41

    # Projectile
    ON_PROJECTILE = 42
    ON_PROJECTILE_CHECK = 43
    ON_PROJECTILE_HIT = 44
    ON_PROJECTILE_EXPIRE = 45

    # Explosions
    ON_EXPLODE = 46
    ON_EXPLODE_CHECK = 47

    # Damage
    ON_DAMAGE = 48
    ON_DAMAGE_CHECK = 49
    ON_DAMAGE_APPLY = 50
    ON_DAMAGE_RESIST = 51

    # Ammo/unload (separate from reload above)
    ON_UNLOAD = 52

    # Stat modifiers (GET_ hooks return values)
    GET_DAMAGE_BONUS = 53
    GET_TO_HIT_BONUS = 54
    GET_SPEED_BONUS = 55
    GET_ARMOR_BONUS = 56
    GET_KNOCKBACK_BONUS = 57
    GET_CRITICAL_BONUS = 58

    # Status effects
    ON_ACID = 59
    ON_POISON = 60
    ON_BLIND = 61
    ON_EFFECT_START = 62
    ON_EFFECT_END = 63

    # Special
    ON_PORTAL = 64
    ON_CUSTOM = 65

    # Additional hooks to reach 68
    ON_STAIRS = 66
    ON_TRIGGER = 67


class HookPriority(IntEnum):
    """
    Hook priority chain order.
    Matches original DoomRL chaining: Trait -> Being -> Item -> Level -> Module -> Challenge -> Core
    """
    TRAIT = 0
    BEING = 1
    ITEM = 2
    LEVEL = 3
    MODULE = 4
    CHALLENGE = 5
    CORE = 6


# Sentinel value to stop hook propagation
HOOK_BLOCK = object()


class HookSystem:
    """
    Central hook dispatch system.

    Manages registration and dispatch of event hooks through a priority chain.
    Hooks propagate TRAIT -> BEING -> ITEM -> LEVEL -> MODULE -> CHALLENGE -> CORE.
    """

    def __init__(self, debug_trace: bool = False):
        """
        Initialize the hook system.

        Args:
            debug_trace: If True, log all hook dispatches for debugging
        """
        self.debug_trace = debug_trace
        # hooks[hook_type][priority] = [callbacks]
        self._hooks: Dict[HookType, Dict[HookPriority, List[Callable]]] = defaultdict(
            lambda: defaultdict(list)
        )

    def register(
        self,
        hook_type: HookType,
        callback: Callable,
        priority: HookPriority = HookPriority.CORE,
    ) -> None:
        """
        Register a callback for a hook at a specific priority level.

        Args:
            hook_type: The type of hook to register for
            callback: Function to call when hook is dispatched
            priority: Priority level in the chain (defaults to CORE)
        """
        if callback not in self._hooks[hook_type][priority]:
            self._hooks[hook_type][priority].append(callback)

    def unregister(
        self,
        hook_type: HookType,
        callback: Callable,
        priority: HookPriority = HookPriority.CORE,
    ) -> None:
        """
        Unregister a callback for a hook.

        Args:
            hook_type: The type of hook to unregister from
            callback: Function to remove
            priority: Priority level (defaults to CORE)
        """
        if callback in self._hooks[hook_type][priority]:
            self._hooks[hook_type][priority].remove(callback)

    def dispatch(
        self,
        hook_type: HookType,
        source: Any,
        *args,
        **kwargs,
    ) -> bool:
        """
        Dispatch a hook through the priority chain.

        Calls all registered callbacks in priority order (TRAIT -> CORE).
        If any callback returns True, the overall result is True.
        If a callback returns HOOK_BLOCK, propagation stops immediately.

        Args:
            hook_type: The type of hook to dispatch
            source: The object triggering the hook
            *args: Positional arguments to pass to callbacks
            **kwargs: Keyword arguments to pass to callbacks

        Returns:
            True if any callback returned True, False otherwise
        """
        if self.debug_trace:
            print(f"[HOOK] Dispatching {hook_type.name} from {source}")

        result = False

        # Iterate through priority chain in order
        for priority in HookPriority:
            if hook_type not in self._hooks:
                continue

            callbacks = self._hooks[hook_type][priority]

            for callback in callbacks:
                try:
                    callback_result = callback(source, *args, **kwargs)

                    if self.debug_trace:
                        print(
                            f"  [{priority.name}] {callback.__name__} -> {callback_result}"
                        )

                    # Check for block sentinel
                    if callback_result is HOOK_BLOCK:
                        if self.debug_trace:
                            print(f"  [BLOCK] Chain stopped by {callback.__name__}")
                        return True

                    # Track if any callback returned True
                    if callback_result:
                        result = True

                except Exception as e:
                    print(
                        f"Error in hook {hook_type.name} [{priority.name}] {callback.__name__}: {e}"
                    )

        return result

    def clear(self) -> None:
        """Clear all registered hooks."""
        self._hooks.clear()

    def get_hook_count(self, hook_type: Optional[HookType] = None) -> int:
        """
        Get count of registered callbacks.

        Args:
            hook_type: If provided, count for specific hook type; otherwise total

        Returns:
            Number of registered callbacks
        """
        if hook_type is not None:
            return sum(
                len(callbacks)
                for callbacks in self._hooks.get(hook_type, {}).values()
            )

        return sum(
            len(callbacks)
            for hook_dict in self._hooks.values()
            for callbacks in hook_dict.values()
        )

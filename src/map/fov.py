"""Field of View (FOV) computation using tcod shadowcasting."""

import numpy as np
import tcod.constants
import tcod.map


def compute_fov(
    transparent: np.ndarray, origin: tuple[int, int], radius: int = 8, algorithm: int = tcod.constants.FOV_RESTRICTIVE
) -> np.ndarray:
    """
    Compute field of view from an origin point.

    Uses tcod's shadowcasting FOV algorithm.

    Args:
        transparent: 2D boolean array [x, y] marking transparent cells
        origin: (x, y) origin position
        radius: FOV radius in tiles (default 8)
        algorithm: tcod FOV algorithm (default FOV_RESTRICTIVE)

    Returns:
        2D boolean array [x, y] marking visible cells
    """
    ox, oy = origin

    # Compute FOV using tcod
    visible = tcod.map.compute_fov(
        transparency=transparent, pov=(ox, oy), radius=radius, light_walls=True, algorithm=algorithm
    )

    return visible

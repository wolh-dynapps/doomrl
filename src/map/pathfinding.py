"""Pathfinding using tcod A* algorithm."""

from typing import List, Tuple
import numpy as np
import tcod.path


def find_path(
    walkable: np.ndarray,
    start: Tuple[int, int],
    goal: Tuple[int, int]
) -> List[Tuple[int, int]]:
    """
    Find a path from start to goal using A* algorithm.

    Args:
        walkable: 2D boolean array [x, y] marking walkable cells
        start: (x, y) start position
        goal: (x, y) goal position

    Returns:
        List of (x, y) positions forming path from start to goal.
        Empty list if no path found.
    """
    # Create cost array (1 for walkable, 0 for blocked)
    cost = np.where(walkable, 1, 0).astype(np.int8, order="F")

    # Create graph and pathfinder
    graph = tcod.path.SimpleGraph(cost=cost, cardinal=2, diagonal=3)
    pathfinder = tcod.path.Pathfinder(graph)
    pathfinder.add_root(start)

    # Find path
    path = pathfinder.path_to(goal)

    # Convert to list of tuples
    return [(int(x), int(y)) for x, y in path]

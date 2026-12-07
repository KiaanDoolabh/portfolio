"""
Maze solver using depth-first search (DFS) and breadth-first search (BFS).

This module provides two functions:
  - solve_maze: finds a path using DFS with backtracking.
  - solve_maze_optimal: finds the shortest path using BFS.
"""

import numpy as np
from collections import deque
from maze import Maze


def solve_maze(maze):
    """Compute a path from start to goal using depth-first search.

    Args:
        maze: A Maze object with a boolean grid, start_position,
              and goal_position.

    Returns:
        A list of (row, col) grid coordinates representing the path
        from start to goal, or an empty list if no path exists.
    """
    # Convert maze cell positions to grid positions
    start_r = 2 * maze.start_position[0] + 1
    start_c = 2 * maze.start_position[1] + 1
    goal_r = 2 * maze.goal_position[0] + 1
    goal_c = 2 * maze.goal_position[1] + 1

    visited = set()
    path = []

    def dfs(r, c):
        """Recursively search for a path to the goal.

        Args:
            r: Current row in the maze grid.
            c: Current column in the maze grid.

        Returns:
            True if the goal is reachable from (r, c), False otherwise.
        """
        if (r, c) == (goal_r, goal_c):
            path.append((r, c))
            return True

        if (r, c) in visited:
            return False

        # Check bounds and whether position is a floor tile
        if r < 0 or r >= maze.shape[0] or c < 0 or c >= maze.shape[1]:
            return False
        if not maze.maze[r, c]:
            return False

        visited.add((r, c))
        path.append((r, c))

        # Try all four neighbors
        for dr, dc in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            if dfs(r + dr, c + dc):
                return True

        # Backtrack if no neighbor leads to the goal
        path.pop()
        return False

    dfs(start_r, start_c)
    return path


def solve_maze_optimal(maze):
    """Compute the shortest path from start to goal using BFS.

    BFS guarantees the shortest path in an unweighted grid because
    it explores all positions at distance d before any at distance d+1.

    Args:
        maze: A Maze object with a boolean grid, start_position,
              and goal_position.

    Returns:
        A list of (row, col) grid coordinates representing the
        shortest path from start to goal, or an empty list if no
        path exists.
    """
    start_r = 2 * maze.start_position[0] + 1
    start_c = 2 * maze.start_position[1] + 1
    goal_r = 2 * maze.goal_position[0] + 1
    goal_c = 2 * maze.goal_position[1] + 1

    visited = {(start_r, start_c)}
    # Each queue entry is (row, col, parent_dict_ref)
    # We store parent pointers to reconstruct the path
    parent = {}
    queue = deque()
    queue.append((start_r, start_c))

    while queue:
        r, c = queue.popleft()

        if (r, c) == (goal_r, goal_c):
            # Reconstruct path by following parent pointers
            path = []
            current = (goal_r, goal_c)
            while current is not None:
                path.append(current)
                current = parent.get(current)
            path.reverse()
            return path

        for dr, dc in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            nr, nc = r + dr, c + dc
            if nr < 0 or nr >= maze.shape[0]:
                continue
            if nc < 0 or nc >= maze.shape[1]:
                continue
            if not maze.maze[nr, nc]:
                continue
            if (nr, nc) in visited:
                continue
            visited.add((nr, nc))
            parent[(nr, nc)] = (r, c)
            queue.append((nr, nc))

    return []


if __name__ == "__main__":
    m = Maze(8)
    m.display()
    solution = solve_maze(m)
    optimal = solve_maze_optimal(m)
    if solution:
        print(f"DFS solution: {len(solution)} steps.")
    if optimal:
        print(f"Optimal (BFS) solution: {len(optimal)} steps.")

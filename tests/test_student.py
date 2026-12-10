
import unittest

from src.model import Grid
from src.registry import run_search
from src.heuristics import heuristic


class StudentTests(unittest.TestCase):

    def test_heuristic_manhattan_distance(self):
        self.assertEqual(heuristic((0, 0), (2, 3)), 5)
        self.assertEqual(heuristic((2, 3), (2, 3)), 0)

    def test_algorithms_on_weighted_map(self):
        grid = Grid(
            (".rrrr.", "......"),
            (0, 0),
            ((0, 5),)
        )

        bfs_result = run_search(grid, "bfs", "terrain")
        ucs_result = run_search(grid, "ucs", "terrain")
        astar_result = run_search(grid, "astar", "terrain")

        # BFS finds the path with the fewest moves.
        self.assertEqual(bfs_result.cost, 21)

        # UCS and A* find the path with the lowest cost.
        self.assertEqual(ucs_result.cost, 7)
        self.assertEqual(astar_result.cost, 7)

        # The paths must start and end at the correct positions.
        self.assertEqual(astar_result.path[0], [0, 0])
        self.assertEqual(astar_result.path[-1], [0, 5])


if __name__ == "__main__":
    unittest.main(verbosity=2)

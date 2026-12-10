"""Complete the required search functions; preserve their signatures.
See the accompanying CHW1.pdf for the provided interfaces and recording contract.
"""
from collections import deque
from heapq import heappop, heappush
from itertools import count
from .contracts import reconstruct_path
from .heuristics import heuristic


def bfs(grid, mode, recorder):
    start = grid.start
    goal = grid.goals[0]

    frontier = deque([start])
    visited = {start}
    parents = {start: None}
    path_cost = {start: 0}

    while frontier:
        current = frontier.popleft()
        current_cost = path_cost[current]

        if current == goal:
            recorder.expand(
                current,
                current_cost,
                len(frontier),
                discovered=[]
            )

            path = reconstruct_path(parents, current)
            return recorder.finish(path, current_cost)

        discovered = []

        for neighbor in grid.neighbors(current):
            if neighbor not in visited:
                visited.add(neighbor)
                parents[neighbor] = current
                path_cost[neighbor] = (
                    current_cost + grid.cost(neighbor, mode)
                )

                frontier.append(neighbor)
                discovered.append(neighbor)

        recorder.expand(
            current,
            current_cost,
            len(frontier),
            discovered=discovered
        )

    return recorder.finish()



def ucs(grid, mode, recorder):
    start = grid.start
    goal = grid.goals[0]

    counter = count()
    frontier = []

    heappush(frontier, (0, next(counter), start)) # sakhtar heap: (g, insertion_order, state)

    best_cost = {start: 0}
    parents = {start: None}

    while frontier:
        current_cost, _, current = heappop(frontier)

        if current_cost != best_cost[current]:
            continue

        if current == goal:
            recorder.expand(
                current,
                current_cost,
                len(frontier),
                discovered=[]
            )

            path = reconstruct_path(parents, current)
            return recorder.finish(path, current_cost)

        discovered = []

        for neighbor in grid.neighbors(current):
            new_cost = current_cost + grid.cost(neighbor, mode)

            if new_cost < best_cost.get(neighbor, float("inf")):
                best_cost[neighbor] = new_cost
                parents[neighbor] = current

                heappush(
                    frontier,
                    (new_cost, next(counter), neighbor)
                )

                discovered.append(neighbor)

        recorder.expand(
            current,
            current_cost,
            len(frontier),
            discovered=discovered
        )

    return recorder.finish()



def astar(grid, mode, recorder):
    start = grid.start
    goal = grid.goals[0]

    counter = count()
    frontier = []

    start_h = heuristic(start, goal)
    heappush(frontier, (start_h, next(counter), 0, start))

    best_cost = {start: 0}
    parents = {start: None}

    while frontier:
        _, _, current_cost, current = heappop(frontier)

        if current_cost != best_cost[current]:
            continue

        current_h = heuristic(current, goal)

        if current == goal:
            recorder.expand(
                current,
                current_cost,
                len(frontier),
                discovered=[],
                h=current_h
            )

            path = reconstruct_path(parents, current)
            return recorder.finish(path, current_cost)

        discovered = []

        for neighbor in grid.neighbors(current):
            new_cost = current_cost + grid.cost(neighbor, mode)

            if new_cost < best_cost.get(neighbor, float("inf")):
                best_cost[neighbor] = new_cost
                parents[neighbor] = current

                neighbor_h = heuristic(neighbor, goal)
                priority = new_cost + neighbor_h

                heappush(
                    frontier,
                    (priority, next(counter), new_cost, neighbor)
                )

                discovered.append(neighbor)

        recorder.expand(
            current,
            current_cost,
            len(frontier),
            discovered=discovered,
            h=current_h
        )

    return recorder.finish()


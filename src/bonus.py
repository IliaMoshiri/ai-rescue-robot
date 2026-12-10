from heapq import heappop, heappush
from itertools import count
from .contracts import reconstruct_path
from .heuristics import heuristic


def greedy(grid, mode, recorder):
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

                heappush(
                    frontier,
                    (neighbor_h, next(counter), new_cost, neighbor)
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



def weighted_astar(grid, mode, recorder, weight=2.0):
    start = grid.start
    goal = grid.goals[0]

    counter = count()
    frontier = []

    start_h = heuristic(start, goal)
    heappush(frontier, (weight * start_h, next(counter), 0, start))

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
                priority = new_cost + weight * neighbor_h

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


def multi_rescue(grid, mode, recorder):
    start = grid.start
    goals = grid.goals

    counter = count()
    frontier = []

    goal_indices = {
        goal: index for index, goal in enumerate(goals)
    }

    full_mask = (1 << len(goals)) - 1

    start_mask = 0
    if start in goal_indices:
        start_mask |= 1 << goal_indices[start]

    start_state = (start[0], start[1], start_mask)

    heappush(frontier, (0, next(counter), start_state))

    best_cost = {start_state: 0}
    parents = {start_state: None}

    while frontier:
        current_cost, _, current = heappop(frontier)

        if current_cost != best_cost[current]:
            continue

        row, col, mask = current

        if mask == full_mask:
            recorder.expand(
                current,
                current_cost,
                len(frontier),
                discovered=[]
            )

            path = reconstruct_path(parents, current)
            return recorder.finish(path, current_cost)

        discovered = []

        for neighbor in grid.neighbors((row, col)):
            new_mask = mask

            if neighbor in goal_indices:
                new_mask |= 1 << goal_indices[neighbor]

            next_state = (
                neighbor[0],
                neighbor[1],
                new_mask
            )

            new_cost = current_cost + grid.cost(neighbor, mode)

            if new_cost < best_cost.get(next_state, float("inf")):
                best_cost[next_state] = new_cost
                parents[next_state] = current

                heappush(
                    frontier,
                    (new_cost, next(counter), next_state)
                )

                discovered.append(next_state)

        recorder.expand(
            current,
            current_cost,
            len(frontier),
            discovered=discovered
        )

    return recorder.finish()

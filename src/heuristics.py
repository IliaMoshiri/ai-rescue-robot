def heuristic(position, goal):
    row_distance = abs(position[0] - goal[0])
    col_distance = abs(position[1] - goal[1])

    return row_distance + col_distance

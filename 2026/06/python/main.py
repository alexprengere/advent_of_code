import sys
import itertools
from collections import defaultdict
from typing import NamedTuple, TypeAlias


class Point(NamedTuple):
    x: int
    y: int

    def move(self, direction: int) -> "Point":
        return Point(self.x + direction, self.y)

    def down(self) -> "Point":
        return Point(self.x, self.y + 1)


Grid: TypeAlias = dict[str, Point]


def transform(grid: Grid, rotation: int = 0, flip: bool = False) -> Grid:
    new_grid: Grid = {}
    for node, (x, y) in grid.items():
        if flip:
            x = -x
        for _ in range(rotation):
            x, y = -y, x
        new_grid[node] = Point(x, y)
    return new_grid


def translate(grid: Grid, t_x: int, t_y: int) -> Grid:
    return {node: Point(p.x + t_x, p.y + t_y) for node, p in grid.items()}


graph: dict[str, set[str]] = defaultdict(set)
for line in sys.stdin:
    source, neighbor_list = line.strip().split("-")
    neighbors = set(neighbor_list.split(","))
    graph[source] |= neighbors
    for neighbor in neighbors:
        graph[neighbor].add(source)
graph = dict(graph)


starting_corner = next(node for node in graph if len(graph[node]) == 2)
grid: Grid = {starting_corner: Point(0, 0)}
current, direction = starting_corner, 1

while True:
    unplaced_neighbors = graph[current].difference(grid)
    if not unplaced_neighbors:
        break
    # We select the next node to place based on the following criteria:
    # 1. Prefer nodes with at most 2 unplaced neighbors to stay in the current row
    # 2. Prefer nodes that have the most placed neighbors (to go horizontally)
    previous, current = current, max(
        unplaced_neighbors,
        key=lambda node: (
            len(graph[node].difference(grid)) <= 2,
            len(graph[node].intersection(grid)),
        ),
    )

    # If we reached the end of a row, we need to go down and reverse the direction
    # The test is a bit tricky as we might be on the last row on the grid.
    if len(unplaced_neighbors) <= 1 and len(graph[current].intersection(grid)) == 1:
        grid[current] = grid[previous].down()
        direction *= -1
    else:
        grid[current] = grid[previous].move(direction)


# PART 1
#
max_x = max(point.x for point in grid.values())
max_y = max(point.y for point in grid.values())
center = Point(max_x // 2, max_y // 2)

for node, point in grid.items():
    if point == center:
        print(node)
        break


# PART 2
#
required: dict[str, Point] = {
    "1": Point(47, 30),
    "2": Point(29, 59),
    "3": Point(56, 35),
}
target_node = "2026"

for rotation, flip in itertools.product(range(4), [False, True]):
    transformed = transform(grid, rotation=rotation, flip=flip)
    t_x = required["1"].x - transformed["1"].x
    t_y = required["1"].y - transformed["1"].y
    transformed = translate(transformed, t_x, t_y)
    if all(transformed[node] == required[node] for node in required):
        target = transformed[target_node]
        print(f"{target.x},{target.y}")
        break

import heapq
import sys
from collections import deque

Coordinate = tuple[int, int]
Direction = Coordinate
Grid = dict[Coordinate, str]
State = tuple[Coordinate, ...]
ShelterDistances = dict[Coordinate, int]

DIRECTIONS: tuple[Direction, ...] = (
    (0, 1),
    (1, 0),
    (0, -1),
    (-1, 0),
)


def parse_grid(text: str) -> Grid:
    """Parse the input into a coordinate-to-cell mapping."""
    return {
        (row_index, column_index): cell
        for row_index, row in enumerate(text.splitlines())
        for column_index, cell in enumerate(row)
    }


def find_shelters_and_robots(
    grid: Grid,
) -> tuple[list[Coordinate], list[Coordinate]]:
    """Return all shelter and robot coordinates."""
    shelters: list[Coordinate] = []
    robots: list[Coordinate] = []

    for coordinate, cell in grid.items():
        if cell == "S":
            shelters.append(coordinate)
        elif cell == "@":
            robots.append(coordinate)

    return shelters, robots


def compute_nearest_shelter_distances(
    grid: Grid,
    shelters: list[Coordinate],
) -> ShelterDistances:
    """Compute each cell's distance to its nearest shelter with multi-source BFS."""
    queue: deque[Coordinate] = deque(shelters)
    distances: ShelterDistances = dict.fromkeys(shelters, 0)

    while queue:
        coord = queue.popleft()
        for dr, dc in DIRECTIONS:
            neighbor = coord[0] + dr, coord[1] + dc
            if grid.get(neighbor, "#") != "#" and neighbor not in distances:
                distances[neighbor] = distances[coord] + 1
                queue.append(neighbor)

    return distances


def apply_broadcast_instruction(
    grid: Grid,
    state: State,
    direction: Direction,
) -> State:
    """Move every robot in one direction, leaving blocked robots in place."""
    dr, dc = direction
    return tuple(
        (
            (coord[0] + dr, coord[1] + dc)
            if grid.get((coord[0] + dr, coord[1] + dc), "#") != "#"
            else coord
        )
        for coord in state
    )


def find_minimum_instruction_count(
    grid: Grid,
    shelters: list[Coordinate],
    robots: list[Coordinate],
    shelter_distances: ShelterDistances,
) -> int:
    """Use A* to find the shortest command sequence that shelters every robot."""
    init_state: State = tuple(robots)
    shelter_coordinates: set[Coordinate] = set(shelters)

    def heuristic(state: State) -> int:
        # Every robot moves at most one step per command, so the farthest
        # robot's distance is a lower bound on the remaining commands.
        return max(shelter_distances[coordinate] for coordinate in state)

    frontier: list[tuple[int, int, State]] = [(heuristic(init_state), 0, init_state)]
    distances: dict[State, int] = {init_state: 0}

    while frontier:
        _, current_distance, current_state = heapq.heappop(frontier)
        if current_distance > distances[current_state]:
            continue
        if all(coordinate in shelter_coordinates for coordinate in current_state):
            return current_distance

        for direction in DIRECTIONS:
            next_state = apply_broadcast_instruction(
                grid,
                current_state,
                direction,
            )
            next_distance = current_distance + 1
            if next_distance < distances.get(next_state, float("inf")):
                distances[next_state] = next_distance
                estimated_total_distance = next_distance + heuristic(next_state)
                heapq.heappush(
                    frontier,
                    (estimated_total_distance, next_distance, next_state),
                )

    raise ValueError("No state places every robot in a shelter")


def compute_independent_instruction_total(grid: Grid) -> int:
    """Sum the broadcast solution for each robot considered independently."""
    shelters, robots = find_shelters_and_robots(grid)
    shelter_distances = compute_nearest_shelter_distances(grid, shelters)
    return sum(
        find_minimum_instruction_count(
            grid,
            shelters,
            [robot],
            shelter_distances,
        )
        for robot in robots
    )


def compute_broadcast_instruction_count(grid: Grid) -> int:
    """Find the minimum instruction count for all robots moving together."""
    shelters, robots = find_shelters_and_robots(grid)
    shelter_distances = compute_nearest_shelter_distances(grid, shelters)
    return find_minimum_instruction_count(
        grid,
        shelters,
        robots,
        shelter_distances,
    )


input_sections = sys.stdin.read().split("\n\n")

part_1_answer = 1
part_2_answer = 1
for section in input_sections:
    grid = parse_grid(section)
    part_1_answer *= compute_independent_instruction_total(grid)
    part_2_answer *= compute_broadcast_instruction_count(grid)

print(part_1_answer)
print(part_2_answer)

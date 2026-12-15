import sys
from collections import deque
from heapq import heappop, heappush
from math import inf

# An expanded room is represented by its shortest distances between the four
# outer sides. This fixed-size summary lets each recursive level be composed
# without materializing the exponentially growing grid.
SIDES = ("L", "R", "T", "B")
DIRECTIONS = {
    "L": (0, -1),
    "R": (0, 1),
    "T": (-1, 0),
    "B": (1, 0),
}
OPPOSITE = {
    "L": "R",
    "R": "L",
    "T": "B",
    "B": "T",
}


def parse_rooms(lines):
    recursive = {}
    mundane = {}
    room_name = None
    section = "recursive"
    row_index = 0

    for line in lines:
        line = line.strip()
        if line.startswith("Room"):
            room_name = line.split('"')[1]
            recursive[room_name] = {}
            mundane[room_name] = {}
            section = "recursive"
            row_index = 0
        elif not line:
            if (
                room_name is not None
                and section == "recursive"
                and recursive[room_name]
            ):
                section = "mundane"
                row_index = 0
        else:
            room = (
                recursive[room_name] if section == "recursive" else mundane[room_name]
            )
            for col_index, value in enumerate(line):
                room[row_index, col_index] = value
            row_index += 1

    return recursive, mundane


rooms_recursive, rooms_mundane = parse_rooms(sys.stdin)


def room_dimensions(room):
    return (
        max(row for row, _ in room) + 1,
        max(col for _, col in room) + 1,
    )


def mundane_distances(room):
    """Return the shortest distances between a mundane room's four doorways."""
    height, width = room_dimensions(room)
    doorways = {
        side: next(
            position
            for position, value in room.items()
            if value == "."
            and (
                (side == "L" and position[1] == 0)
                or (side == "R" and position[1] == width - 1)
                or (side == "T" and position[0] == 0)
                or (side == "B" and position[0] == height - 1)
            )
        )
        for side in SIDES
    }
    distances = {}

    for start_side, start in doorways.items():
        queue = deque([start])
        distance_from_start = {start: 0}
        while queue:
            row, col = queue.popleft()
            for neighbor in (
                (row - 1, col),
                (row + 1, col),
                (row, col - 1),
                (row, col + 1),
            ):
                if room.get(neighbor) == "." and neighbor not in distance_from_start:
                    distance_from_start[neighbor] = distance_from_start[row, col] + 1
                    queue.append(neighbor)

        for end_side, end in doorways.items():
            distances[start_side, end_side] = distance_from_start.get(end, inf)

    return distances


def recursive_distances(room, child_distances):
    """Compose child summaries into the four-side summary of a recursive room."""
    height, width = room_dimensions(room)
    # A graph node identifies one side of one child room in the template.
    boundaries = {
        "L": [(row, 0, "L") for row in range(height)],
        "R": [(row, width - 1, "R") for row in range(height)],
        "T": [(0, col, "T") for col in range(width)],
        "B": [(height - 1, col, "B") for col in range(width)],
    }
    distances = {}

    for start_side, starts in boundaries.items():
        queue = [(0, start) for start in starts]
        distance_from_start = dict.fromkeys(starts, 0)

        while queue:
            distance, (row, col, entry_side) = heappop(queue)
            if distance != distance_from_start[row, col, entry_side]:
                continue

            room_type = room[row, col]
            # Move through the child using its already-computed distance table.
            for exit_side in SIDES:
                neighbor = (row, col, exit_side)
                new_distance = (
                    distance + child_distances[room_type][entry_side, exit_side]
                )
                if new_distance < distance_from_start.get(neighbor, inf):
                    distance_from_start[neighbor] = new_distance
                    heappush(queue, (new_distance, neighbor))

            # Crossing a shared boundary enters the opposite side of the
            # adjacent child and costs one physical step.
            row_delta, col_delta = DIRECTIONS[entry_side]
            neighbor_row = row + row_delta
            neighbor_col = col + col_delta
            if 0 <= neighbor_row < height and 0 <= neighbor_col < width:
                neighbor = (neighbor_row, neighbor_col, OPPOSITE[entry_side])
                new_distance = distance + 1
                if new_distance < distance_from_start.get(neighbor, inf):
                    distance_from_start[neighbor] = new_distance
                    heappush(queue, (new_distance, neighbor))

        for end_side, ends in boundaries.items():
            distances[start_side, end_side] = min(
                distance_from_start.get(end, inf) for end in ends
            )

    return distances


def nested_shortest_distance(room_name, expansions):
    # Mundane rooms are the base case. The initial recursive deployment is one
    # composition level, so eight further expansions require nine compositions.
    distances = {name: mundane_distances(room) for name, room in rooms_mundane.items()}
    for _ in range(expansions + 1):
        distances = {
            name: recursive_distances(room, distances)
            for name, room in rooms_recursive.items()
        }
    return distances[room_name]["L", "R"]


if __name__ == "__main__":
    print(nested_shortest_distance("T", 8))

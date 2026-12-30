from collections import deque
import random


DIRECTIONS: dict[str, tuple[int, int, int, int]] = {
    "N": (1, 0, -1, 4),
    "E": (2, 1, 0, 8),
    "S": (4, 0, 1, 1),
    "W": (8, -1, 0, 2)
}

PATTERN_42: list[str] = [
    "#...###",
    "#.....#",
    "###.###",
    "..#.#..",
    "..#.###",
]


class MazeGenerator:
    """Generate a maze as a grid of cells with walls.

    Attributes:
        cells: Rows of cells, read as cells[y][x]. Each cell is the sum of
            its closed walls: north 1, east 2, south 4, west 8.
        pattern: Coordinates (x, y) of the cells that draw the "42".
    """

    def __init__(self, width: int, height: int, entry: tuple[int, int],
                 exit_: tuple[int, int], perfect: bool = False,
                 seed: int | None = None) -> None:
        """Save the settings and create a grid with every wall closed.

        Args:
            width: Number of columns.
            height: Number of rows.
            entry: Coordinates (x, y) of the entry cell.
            exit_: Coordinates (x, y) of the exit cell.
            perfect: Whether the maze must have no loops.
            seed: Seed for the random generator, to repeat the same mazes.

        Raises:
            ValueError: If the size, the entry or the exit is not valid.
        """
        if width < 1 or height < 1:
            raise ValueError("WIDTH and HEIGHT must be at least 1")
        if not perfect and (width < 7 or height < 7):
            raise ValueError("PERFECT=False needs WIDTH and "
                             "HEIGHT of at least 7")
        for x, y in (entry, exit_):
            if not (0 <= x < width and 0 <= y < height):
                raise ValueError("ENTRY and EXIT must be inside the maze")
        if entry == exit_:
            raise ValueError("ENTRY and EXIT cannot have the same "
                             "coordinates")
        self.width = width
        self.height = height
        self.entry = entry
        self.exit_ = exit_  # exit_ because exit already exist
        self.perfect = perfect
        self.rng = random.Random(seed)
        self.pattern: set[tuple[int, int]] = set()  # 42 pattern
        self.cells: list[list[int]] = [[15 for _ in range(width)]
                                       for _ in range(height)]

    def _open_wall(self, x: int, y: int, direction: str) -> None:
        """Open the wall between a cell and its neighbour.

        Do nothing if the neighbour is outside the maze.

        Args:
            x: Column of the cell.
            y: Row of the cell.
            direction: One of "N", "E", "S" or "W".
        """
        bit, dx, dy, opposite = DIRECTIONS[direction]
        nx = x + dx
        ny = y + dy
        if not 0 <= nx < self.width:
            return
        if not 0 <= ny < self.height:
            return
        self.cells[y][x] &= ~bit
        self.cells[ny][nx] &= ~opposite

    def _place_pattern(self) -> None:
        """Mark the cells that draw the "42" in the centre of the maze.

        Print an error and leave the maze without it if it does not fit.

        Raises:
            ValueError: If the entry or the exit is inside the "42".
        """
        if self.width < 9 or self.height < 7:
            print("Error: maze too small for the 42 pattern")
            return
        start_x = self.width // 2 - 3
        start_y = self.height // 2 - 2
        for row_index, row in enumerate(PATTERN_42):
            for col_index, char in enumerate(row):
                if char == "#":
                    self.pattern.add((start_x + col_index,
                                      start_y + row_index))
        if self.entry in self.pattern or self.exit_ in self.pattern:
            raise ValueError("ENTRY and EXIT cannot be inside the 42 pattern")

    def _carve(self) -> None:
        """Carve a perfect maze from the entry with a depth-first search."""
        stack = [self.entry]
        visited = {self.entry} | self.pattern
        while stack:
            x, y = stack[-1]
            options: list[str] = []
            for directions, (_, dx, dy, _) in DIRECTIONS.items():
                nx = x + dx
                ny = y + dy
                if (0 <= nx < self.width and 0 <= ny < self.height
                        and (nx, ny) not in visited):
                    options.append(directions)
            if options:
                direction = self.rng.choice(options)
                self._open_wall(x, y, direction)
                _, dx, dy, _ = DIRECTIONS[direction]
                cell = (x + dx, y + dy)
                visited.add(cell)
                stack.append(cell)
            else:
                stack.pop()

    def _dead_ends(self) -> list[tuple[int, int]]:
        """Find the cells with only one exit.

        Returns:
            Coordinates (x, y) of each dead end.
        """
        found: list[tuple[int, int]] = []
        for y, row in enumerate(self.cells):
            for x, cell in enumerate(row):
                if cell.bit_count() == 3:
                    found.append((x, y))
        return found

    def _add_loops(self) -> None:
        """Open one more wall in each dead end to create loops."""
        for x, y in self._dead_ends():
            if self.cells[y][x].bit_count() != 3:
                continue
            options: list[str] = []
            for directions, (bit, dx, dy, _) in DIRECTIONS.items():
                nx = x + dx
                ny = y + dy
                if (self.cells[y][x] & bit and
                        0 <= nx < self.width and 0 <= ny < self.height
                        and (nx, ny) not in self.pattern):
                    options.append(directions)
            if options:
                direction = self.rng.choice(options)
                self._open_wall(x, y, direction)

    def generate(self) -> None:
        """Create a new random maze, replacing the previous one.

        Raises:
            ValueError: If the entry or the exit is inside the "42".
        """
        self.cells = [[15 for _ in range(self.width)]
                      for _ in range(self.height)]
        self._place_pattern()
        self._carve()
        if not self.perfect:
            self._add_loops()

    def solve(self) -> str:
        """Find the shortest path from the entry to the exit.

        Must be called after generate().

        Returns:
            The steps of the path, using the letters N, E, S and W.
        """
        queue = deque([self.entry])
        came_from: dict[tuple[int, int], tuple[int, int, str]] = {}
        visited = {self.entry}
        while queue:
            x, y = queue.popleft()
            for direction, (bit, dx, dy, _) in DIRECTIONS.items():
                nx = x + dx
                ny = y + dy
                if (not self.cells[y][x] & bit and (nx, ny) not in visited):
                    visited.add((nx, ny))
                    came_from[(nx, ny)] = (x, y, direction)
                    queue.append((nx, ny))
        path: list[str] = []
        cell = self.exit_
        while cell != self.entry:
            x, y, direction = came_from[cell]
            path.append(direction)
            cell = x, y
        return "".join(reversed(path))

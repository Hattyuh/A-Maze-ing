"""Grid structure of a maze: walls, cells and the grid that holds them."""

import sys
from enum import IntFlag


class Wall(IntFlag):
    """One side of a cell, valued as its bit in the hexadecimal encoding."""

    NORTH = 0b0001
    EAST = 0b0010
    SOUTH = 0b0100
    WEST = 0b1000


WALL_PAIRS: dict[Wall, Wall] = {
    Wall.NORTH: Wall.SOUTH,
    Wall.EAST: Wall.WEST,
    Wall.SOUTH: Wall.NORTH,
    Wall.WEST: Wall.EAST
}


class Cell:
    """A single maze cell.

    Attributes:
        pos: The ``(x, y)`` position of the cell in the grid.
        walls: Bitmask of closed walls (see ``Wall``); starts fully closed.
        visited: Whether the generator has already carved into this cell.
        blocked: Whether the cell belongs to the "42" pattern.
        entry: Whether the cell is the maze entry.
        exit: Whether the cell is the maze exit.
    """

    def __init__(self, pos: tuple[int, int]) -> None:
        """Create a fully closed cell.

        Args:
            pos: The ``(x, y)`` position of the cell.
        """
        self.pos: tuple[int, int] = pos
        self.walls: int = 0b1111
        self.visited: bool = False
        self.blocked: bool = False
        self.entry: bool = False
        self.exit: bool = False

    def is_wall_up(self, wall: Wall) -> bool:
        """Return whether the given wall of the cell is closed."""
        return bool(self.walls & wall)

    def is_available(self) -> bool:
        """Return whether the generator may still carve into this cell."""
        return not self.blocked and not self.visited

    def is_dead_end(self) -> bool:
        """Return whether the cell has exactly one open side."""
        return self.walls.bit_count() == 3

    def remove_wall(self, wall: Wall) -> None:
        """Open the given wall of this cell only."""
        self.walls &= ~wall

    def add_wall(self, wall: Wall) -> None:
        """Close the given wall of this cell only."""
        self.walls |= wall


class Grid:
    """A rectangular grid of cells, indexed as ``cells[y][x]``.

    Attributes:
        width: Number of columns.
        height: Number of rows.
        cells: The cells, row by row.
    """

    def __init__(self, width: int, height: int) -> None:
        """Create a grid of fully closed cells.

        Args:
            width: Number of columns.
            height: Number of rows.
        """
        self.width = width
        self.height = height
        self.keep_centre_open: bool = True
        self.cells: list[list[Cell]] = self.create_grid()

    def create_grid(self) -> list[list[Cell]]:
        """Build and return the rows of fresh cells."""
        grid: list[list[Cell]] = []
        for y in range(self.height):
            row: list[Cell] = []
            for x in range(self.width):
                row.append(Cell((x, y)))
            grid.append(row)
        return grid

    def get_centre_positions(self) -> set[tuple[int, int]]:
        """Return the ``(x, y)`` cell(s) at the middle of the grid.

        An odd dimension has a single middle index, an even one has two,
        so the centre is made of one, two or four cells.
        """
        def middles(size: int) -> list[int]:
            if size % 2:
                return [size // 2]
            return [size // 2 - 1, size // 2]

        return {
            (x, y)
            for x in middles(self.width)
            for y in middles(self.height)
        }

    def _set_entry_point(self, entry_point: tuple[int, int]) -> None:
        self.cells[entry_point[1]][entry_point[0]].entry = True

    def _set_exit_point(self, exit_point: tuple[int, int]) -> None:
        self.cells[exit_point[1]][exit_point[0]].exit = True

    def _find_logo_position(
            self,
            logo: list[str],
            logo_width: int,
            logo_height: int
    ) -> tuple[int, int] | None:
        """Find the valid logo position closest to the grid centre.

        The logo always keeps a one-cell margin from the outer border.

        Returns:
            The top-left ``(x, y)`` of the logo, or ``None`` if no
            position is valid.
        """
        center: tuple[int, int] = (
            (self.width - logo_width) // 2,
            (self.height - logo_height) // 2
        )
        if self._can_place_logo(logo, center[0], center[1]):
            return center
        best_position: tuple[int, int] | None = None
        best_distance: float = float("inf")
        for y in range(1, self.height - logo_height):
            for x in range(1, self.width - logo_width):
                if self._can_place_logo(logo, x, y):
                    distance: int = abs(center[0] - x) + abs(center[1] - y)
                    if distance < best_distance:
                        best_position = (x, y)
                        best_distance = distance
        return best_position

    def _can_place_logo(
        self,
        logo: list[str],
        start_x: int,
        start_y: int
    ) -> bool:
        """Return whether the logo fits at ``(start_x, start_y)``.

        The logo must not cover the entry or the exit. When
        ``keep_centre_open`` is set, it must also leave at least one centre
        cell open (the player start of a Pac-Man-like board).
        """
        centre: set[tuple[int, int]] = set()
        if self.keep_centre_open:
            centre = self.get_centre_positions()
        covered_centre: int = 0
        for y in range(len(logo)):
            for x in range(len(logo[0])):
                if logo[y][x] != "1":
                    continue
                cell: Cell = self.cells[start_y + y][start_x + x]
                if cell.entry or cell.exit:
                    return False
                if cell.pos in centre:
                    covered_centre += 1
        return not centre or covered_centre < len(centre)

    def _set_logo(self, logo: list[str]) -> None:
        """Mark the "42" cells as blocked, or warn if it cannot fit."""
        if not logo:
            return
        logo_width: int = len(logo[0])
        logo_height: int = len(logo)
        if (
            logo_height > self.height - 2
            or logo_width > self.width - 2
        ):
            print(
                "Warning: the maze is too small for the '42' pattern, "
                "it is omitted",
                file=sys.stderr
            )
            return
        logo_pos: tuple[int, int] | None = self._find_logo_position(
            logo, logo_width, logo_height
        )
        if logo_pos is None:
            print(
                "Warning: the '42' pattern cannot be placed without "
                "covering the entry, the exit or the centre, it is omitted",
                file=sys.stderr
            )
            return
        start_x, start_y = logo_pos
        for y in range(logo_height):
            for x in range(logo_width):
                cell: Cell = self.cells[start_y + y][start_x + x]
                cell.blocked = logo[y][x] == "1"

    def setup_grid(
        self,
        logo: list[str],
        entry_point: tuple[int, int],
        exit_point: tuple[int, int],
        keep_centre_open: bool = True
    ) -> None:
        """Mark the entry, the exit and the "42" pattern on the grid.

        Args:
            logo: Rows of ``"0"``/``"1"``; ``"1"`` is a fully closed cell.
                An empty list disables the pattern.
            entry_point: Entry ``(x, y)``.
            exit_point: Exit ``(x, y)``.
            keep_centre_open: Keep the "42" off the centre cell(s), as a
                Pac-Man-like board needs. Perfect mazes can pass ``False``
                to give the pattern more room.
        """
        self.keep_centre_open = keep_centre_open
        self._set_entry_point(entry_point)
        self._set_exit_point(exit_point)
        self._set_logo(logo)

    def get_cell_neighbor(self, cell: Cell, direction: Wall) -> Cell | None:
        """Return the neighbour of ``cell`` on ``direction``, if any."""
        if direction == Wall.NORTH:
            coordinates: tuple[int, int] = (cell.pos[0], cell.pos[1] - 1)
        elif direction == Wall.EAST:
            coordinates = (cell.pos[0] + 1, cell.pos[1])
        elif direction == Wall.SOUTH:
            coordinates = (cell.pos[0], cell.pos[1] + 1)
        elif direction == Wall.WEST:
            coordinates = (cell.pos[0] - 1, cell.pos[1])
        else:
            return None
        if (
            not 0 <= coordinates[0] < self.width
            or not 0 <= coordinates[1] < self.height
        ):
            return None
        return self.cells[coordinates[1]][coordinates[0]]

    def get_available_neighbors(self, cell: Cell) -> list[tuple[Wall, Cell]]:
        """Return the neighbours the generator may still carve into."""
        available_neighbors: list[tuple[Wall, Cell]] = []
        for direction in Wall:
            neighbor: Cell | None = self.get_cell_neighbor(cell, direction)
            if neighbor is not None and neighbor.is_available():
                available_neighbors.append((direction, neighbor))
        return available_neighbors

    def connect_cells(self, cell: Cell, direction: Wall) -> None:
        """Open the wall between ``cell`` and its neighbour, on both sides.

        Nothing happens on the outer border or next to a "42" cell.
        """
        neighbor: Cell | None = self.get_cell_neighbor(cell, direction)
        if (
            neighbor is not None
            and not neighbor.blocked
            and not cell.blocked
        ):
            cell.remove_wall(direction)
            neighbor.remove_wall(WALL_PAIRS[direction])

    def disconnect_cells(self, cell: Cell, direction: Wall) -> None:
        """Close the wall between ``cell`` and its neighbour, on both sides.

        Nothing happens on the outer border or next to a "42" cell.
        """
        neighbor: Cell | None = self.get_cell_neighbor(cell, direction)
        if (
            neighbor is not None
            and not neighbor.blocked
            and not cell.blocked
        ):
            cell.add_wall(direction)
            neighbor.add_wall(WALL_PAIRS[direction])

    def get_dead_ends(self) -> list[Cell]:
        """Return every cell that has exactly one open side."""
        dead_ends: list[Cell] = []
        for row in self.cells:
            for cell in row:
                if cell.is_dead_end():
                    dead_ends.append(cell)
        return dead_ends

    def get_removable_walls(self, cell: Cell) -> list[Wall]:
        """Return the closed walls of ``cell`` that lead to a normal cell."""
        removable_walls: list[Wall] = []
        if cell.blocked:
            return removable_walls
        for direction in Wall:
            if cell.is_wall_up(direction):
                neighbor: Cell | None = self.get_cell_neighbor(cell, direction)
                if neighbor is not None and not neighbor.blocked:
                    removable_walls.append(direction)
        return removable_walls

    def get_open_cells(self) -> list[Cell]:
        """Return every cell with no wall at all."""
        open_cells: list[Cell] = []
        for row in self.cells:
            for cell in row:
                if cell.walls == 0:
                    open_cells.append(cell)
        return open_cells

    def get_open_areas(self, open_cells: list[Cell]) -> list[Cell]:
        """Return the centres of 3x3 open areas among ``open_cells``.

        An open cell is the centre of a 3x3 open area when none of its
        four neighbours has a wall across the area (perpendicular to the
        side shared with the centre).
        """
        open_areas: list[Cell] = []
        for cell in open_cells:
            wall_count: int = 0
            for direction in Wall:
                neighbor: Cell | None = self.get_cell_neighbor(cell, direction)
                if neighbor is None:
                    continue
                for side in Wall:
                    if side in (direction, WALL_PAIRS[direction]):
                        continue
                    if neighbor.is_wall_up(side):
                        wall_count += 1
            if wall_count == 0:
                open_areas.append(cell)
        return open_areas

    def get_internal_walls(self) -> list[tuple[Cell, Wall]]:
        """Return each closed wall between two normal cells, once.

        Every wall is given as ``(cell, Wall.EAST)`` or
        ``(cell, Wall.SOUTH)`` so it is not listed twice.
        """
        walls: list[tuple[Cell, Wall]] = []
        for row in self.cells:
            for cell in row:
                for direction in (Wall.EAST, Wall.SOUTH):
                    neighbor: Cell | None = self.get_cell_neighbor(
                        cell, direction
                    )
                    if (
                        neighbor is not None
                        and cell.is_wall_up(direction)
                        and not cell.blocked
                        and not neighbor.blocked
                    ):
                        walls.append((cell, direction))
        return walls

    def count_loops(self) -> int:
        """Return the number of independent loops of the maze.

        For a connected maze this is ``passages - cells + 1``: a perfect
        maze (a tree) has 0, and each extra passage adds one loop.
        """
        cells: int = 0
        passages: int = 0
        for row in self.cells:
            for cell in row:
                if cell.blocked:
                    continue
                cells += 1
                for direction in (Wall.EAST, Wall.SOUTH):
                    if (
                        not cell.is_wall_up(direction)
                        and self.get_cell_neighbor(cell, direction)
                    ):
                        passages += 1
        return max(0, passages - cells + 1)

    def get_reachable_neighbors(self, cell: Cell) -> list[tuple[Wall, Cell]]:
        """Return the neighbours reachable from ``cell`` through open walls."""
        reachable_neighbors: list[tuple[Wall, Cell]] = []
        for direction in Wall:
            if not cell.is_wall_up(direction):
                neighbor: Cell | None = self.get_cell_neighbor(cell, direction)
                if (
                    neighbor is not None
                    and not neighbor.is_wall_up(WALL_PAIRS[direction])
                ):
                    reachable_neighbors.append((direction, neighbor))
        return reachable_neighbors

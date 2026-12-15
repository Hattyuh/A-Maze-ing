"""Interactive MiniLibX window that displays a ``Maze``."""

import os
import random
from enum import IntEnum

from mlx import Mlx

from mazegen.maze import Maze
from mazegen.maze_grid import Wall

MIN_CELL_SIZE: int = 4
MAX_CELL_SIZE: int = 40
MAX_WINDOW_WIDTH: int = 1920
MAX_WINDOW_HEIGHT: int = 1080


class Key(IntEnum):
    """X11 key codes of the keys the visualizer reacts to."""

    ESCAPE = 0xFF1B
    P = 0x70
    R = 0x72
    C = 0x63


class Theme:
    """A named colour palette; colours are ``0xAARRGGBB`` integers."""

    def __init__(
        self,
        name: str,
        path_color: int,
        logo_color: int,
        entry_color: int,
        exit_color: int,
        wall_color: int,
        text_color: int,
        base_color: int
    ) -> None:
        """Store the colours of the theme.

        Args:
            name: Display name of the theme.
            path_color: Dots of the shortest path.
            logo_color: Cells of the "42" pattern.
            entry_color: The entry cell.
            exit_color: The exit cell.
            wall_color: The maze walls.
            text_color: Legend and controls text.
            base_color: Floor of normal cells.
        """
        self.name = name
        self.path_color = path_color
        self.logo_color = logo_color
        self.entry_color = entry_color
        self.exit_color = exit_color
        self.wall_color = wall_color
        self.text_color = text_color
        self.base_color = base_color


AVAILABLE_THEMES: list[Theme] = [
    Theme(
        name="Techno",
        path_color=0xfff5a201,
        logo_color=0xff013C58,
        entry_color=0xffffd35b,
        exit_color=0xffffba42,
        wall_color=0xffa8e8F9,
        text_color=0xffa8e8F9,
        base_color=0xff00537a
    ),
    Theme(
        name="Japan",
        path_color=0xffe29578,
        logo_color=0xff006d77,
        entry_color=0xffffddd2,
        exit_color=0xffe8aa93,
        wall_color=0xffedf6f9,
        text_color=0xffedf6f9,
        base_color=0xff83c5be
    ),
    Theme(
        name="GT",
        path_color=0xffe29578,
        logo_color=0xff3b146b,
        entry_color=0xfff35a78,
        exit_color=0xfff87572,
        wall_color=0xffffc857,
        text_color=0xffe29578,
        base_color=0xff7b208f
    ),
    Theme(
        name="MC",
        path_color=0xff8B4513,
        logo_color=0xff654832,
        entry_color=0xff87CEEB,
        exit_color=0xff81acff,
        wall_color=0xffffffff,
        text_color=0xffffffff,
        base_color=0xff497537
    )
]

CONTROLS: list[str] = [
    "[R] Regenerate maze",
    "[P] Show / hide path",
    "[C] Change theme",
    "[ESC] Quit",
]


class VisualizerConfig:
    """Layout and state of the window (sizes are in pixels)."""

    def __init__(self) -> None:
        """Set the default layout and the first theme."""
        self.window_width: int = 1000
        self.window_height: int = 600
        self.legend_width: int = 250
        self.legend_height: int = 540
        self.margin: int = 30
        self.cell_size: int = 30
        self.mark_size: int = 30
        self.wall_thickness: int = 1
        self.maze_pos: tuple[int, int] = (0, 0)
        self.point_radius: int = 1
        self.is_path_on: bool = True
        self.window_title: str = "A_maze_ing"
        self.theme_index: int = 0
        self.theme: Theme = AVAILABLE_THEMES[self.theme_index]


class MazeVisualizer:
    """Draw a ``Maze`` in an MLX window and handle the keyboard.

    Keys: ``R`` regenerates, ``P`` shows/hides the path, ``C`` cycles the
    colour theme, ``ESC`` (or closing the window) quits.
    """

    def __init__(self, maze: Maze) -> None:
        """Open the window and compute the layout.

        Args:
            maze: The maze to display; it is regenerated in place on ``R``.

        Raises:
            RuntimeError: If MLX cannot start, or the maze does not fit on
                the screen.
        """
        self.maze = maze
        self.mlx = Mlx()
        self.config = VisualizerConfig()
        self._setup_visualizer()

    def _setup_visualizer(self) -> None:
        """Start MLX, open a window sized to the maze, register hooks."""
        if not (
            os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")
        ):
            raise RuntimeError(
                "no graphical display found (DISPLAY / WAYLAND_DISPLAY "
                "unset); the maze was still written to "
                f"{self.maze.user_config.output_file}"
            )
        self.mlx_ptr = self.mlx.mlx_init()
        if not self.mlx_ptr:
            raise RuntimeError(
                "cannot initialise MiniLibX (is a graphical display "
                "available?)"
            )
        self._setup_layout()
        self.win_ptr = self.mlx.mlx_new_window(
            self.mlx_ptr,
            self.config.window_width,
            self.config.window_height,
            self.config.window_title
        )
        if not self.win_ptr:
            self._cleanup()
            raise RuntimeError("cannot open the MiniLibX window")
        self._register_event()

    def _setup_layout(self) -> None:
        """Size the cells and the window from the maze, within the screen.

        ``mlx_get_screen_size`` returns the whole desktop, which spans
        every monitor, so the window is also capped to
        ``MAX_WINDOW_WIDTH`` x ``MAX_WINDOW_HEIGHT`` to fit on one screen.

        Raises:
            RuntimeError: If the cells would be smaller than
                ``MIN_CELL_SIZE``.
        """
        _, screen_width, screen_height = self.mlx.mlx_get_screen_size(
            self.mlx_ptr
        )
        max_width: int = min(screen_width, MAX_WINDOW_WIDTH)
        max_height: int = min(int(screen_height * 0.9) - 27, MAX_WINDOW_HEIGHT)
        self._set_cell_size(max_width, max_height)
        if self.config.cell_size < MIN_CELL_SIZE:
            self._cleanup()
            raise RuntimeError(
                f"the maze ({self.maze.grid.width}x{self.maze.grid.height}) "
                "is too large to be displayed on this screen"
            )
        self.config.window_width = (
            self.config.legend_width
            + self.maze.grid.width * self.config.cell_size
            + self.config.margin
        )
        self.config.window_height = max(
            self.config.legend_height,
            self.maze.grid.height * self.config.cell_size
            + 2 * self.config.margin
        )
        self._set_maze_pos()
        self._set_point_radius()

    def run(self) -> None:
        """Draw the maze and block in the MLX event loop until quit."""
        self._draw_maze()
        self.mlx.mlx_loop(self.mlx_ptr)
        self.mlx.mlx_destroy_window(self.mlx_ptr, self.win_ptr)
        self._cleanup()

    def close(self, data: object = None) -> None:
        """Leave the event loop (ESC key or window close button)."""
        self.mlx.mlx_loop_exit(self.mlx_ptr)

    def _redraw(self) -> None:
        """Clear the window and draw everything again."""
        self.mlx.mlx_clear_window(self.mlx_ptr, self.win_ptr)
        self._draw_maze()

    def _handle_key(self, key: int, data: object = None) -> None:
        """React to a key press."""
        if key == Key.ESCAPE:
            self.close()
        elif key == Key.P:
            self.config.is_path_on = not self.config.is_path_on
            if self.config.is_path_on:
                self._show_path(self.config.theme.path_color)
            else:
                self._show_path(self.config.theme.base_color)
        elif key == Key.R:
            self.maze.update_user_config({"seed": random.randint(0, 2**31)})
            self.maze.update_maze()
            self.maze.write_output_file()
            self._redraw()
        elif key == Key.C:
            self._change_theme()
            self._redraw()

    def _change_theme(self) -> None:
        """Switch to the next theme, wrapping around."""
        self.config.theme_index = (
            (self.config.theme_index + 1) % len(AVAILABLE_THEMES)
        )
        self.config.theme = AVAILABLE_THEMES[self.config.theme_index]

    def _register_event(self) -> None:
        """Hook the keyboard and the window close button (event 33)."""
        self.mlx.mlx_key_hook(self.win_ptr, self._handle_key, None)
        self.mlx.mlx_hook(self.win_ptr, 33, 0, self.close, None)

    def _cleanup(self) -> None:
        """Release MLX resources."""
        self.mlx.mlx_release(self.mlx_ptr)

    def _set_cell_size(self, max_width: int, max_height: int) -> None:
        """Pick the largest cell, up to ``MAX_CELL_SIZE``, that fits.

        Args:
            max_width: Largest allowed window width.
            max_height: Largest allowed window height.
        """
        cell_width: int = (
            (max_width - self.config.legend_width - self.config.margin)
            // self.maze.grid.width
        )
        cell_height: int = (
            (max_height - 2 * self.config.margin) // self.maze.grid.height
        )
        self.config.cell_size = min(cell_width, cell_height, MAX_CELL_SIZE)

    def _set_point_radius(self) -> None:
        """Size the path dots relative to the cell size."""
        self.config.point_radius = max(
            1,
            (self.config.cell_size - self.config.wall_thickness * 6) // 2
        )

    def _set_maze_pos(self) -> None:
        """Place the maze right of the legend, centred vertically.

        The top-left pixel is stored as ``(x, y)``.
        """
        self.config.maze_pos = (
            self.config.legend_width,
            (
                self.config.window_height
                - self.maze.grid.height * self.config.cell_size
            ) // 2
        )

    def _draw_rectangle(
            self,
            x: int,
            y: int,
            width: int,
            height: int,
            color: int
    ) -> None:
        """Fill a rectangle whose top-left corner is ``(x, y)``."""
        for py in range(y, y + height):
            for px in range(x, x + width):
                self.mlx.mlx_pixel_put(
                    self.mlx_ptr, self.win_ptr, px, py, color
                )

    def _draw_circle(
        self,
        cx: int,
        cy: int,
        radius: int,
        color: int
    ) -> None:
        """Fill a disc centred on ``(cx, cy)``."""
        for py in range(cy - radius, cy + radius + 1):
            for px in range(cx - radius, cx + radius + 1):
                if (px - cx) ** 2 + (py - cy) ** 2 <= radius ** 2:
                    self.mlx.mlx_pixel_put(
                        self.mlx_ptr, self.win_ptr, px, py, color
                    )

    def _draw_cell(self, x: int, y: int, color: int) -> None:
        """Fill one cell whose top-left pixel is ``(x, y)``."""
        self._draw_rectangle(
            x, y, self.config.cell_size, self.config.cell_size, color
        )

    def _draw_gate(self, x: int, y: int, color: int) -> None:
        """Fill the inside of an entry/exit cell, leaving its walls."""
        inner: int = self.config.cell_size - self.config.wall_thickness
        self._draw_rectangle(
            x + self.config.wall_thickness,
            y + self.config.wall_thickness,
            inner,
            inner,
            color
        )

    def _draw_horizontal_wall(self, x: int, y: int, size: int) -> None:
        """Draw a wall of ``size`` pixels to the right of ``(x, y)``."""
        self._draw_rectangle(
            x,
            y,
            size + self.config.wall_thickness,
            self.config.wall_thickness,
            self.config.theme.wall_color
        )

    def _draw_vertical_wall(self, x: int, y: int, size: int) -> None:
        """Draw a wall of ``size`` pixels below ``(x, y)``."""
        self._draw_rectangle(
            x,
            y,
            self.config.wall_thickness,
            size + self.config.wall_thickness,
            self.config.theme.wall_color
        )

    def _cell_origin(self, cell_x: int, cell_y: int) -> tuple[int, int]:
        """Return the top-left pixel of the cell at ``(cell_x, cell_y)``."""
        return (
            self.config.maze_pos[0] + cell_x * self.config.cell_size,
            self.config.maze_pos[1] + cell_y * self.config.cell_size
        )

    def _draw_maze_base(self) -> None:
        """Fill every cell: floor, "42" cells, entry and exit."""
        theme: Theme = self.config.theme
        for row in self.maze.grid.cells:
            for cell in row:
                x, y = self._cell_origin(*cell.pos)
                if cell.blocked:
                    self._draw_cell(x, y, theme.logo_color)
                else:
                    self._draw_cell(x, y, theme.base_color)
                if cell.entry:
                    self._draw_gate(x, y, theme.entry_color)
                elif cell.exit:
                    self._draw_gate(x, y, theme.exit_color)

    def _draw_maze_walls(self) -> None:
        """Draw every closed wall of every cell."""
        size: int = self.config.cell_size
        for row in self.maze.grid.cells:
            for cell in row:
                x, y = self._cell_origin(*cell.pos)
                if cell.is_wall_up(Wall.NORTH):
                    self._draw_horizontal_wall(x, y, size)
                if cell.is_wall_up(Wall.WEST):
                    self._draw_vertical_wall(x, y, size)
                if cell.is_wall_up(Wall.SOUTH):
                    self._draw_horizontal_wall(x, y + size, size)
                if cell.is_wall_up(Wall.EAST):
                    self._draw_vertical_wall(x + size, y, size)

    def _show_path(self, color: int) -> None:
        """Draw a dot of ``color`` on every path cell between the gates."""
        half: int = self.config.cell_size // 2
        for cell in self.maze.solver.solution_path:
            if cell.entry or cell.exit:
                continue
            x, y = self._cell_origin(*cell.pos)
            self._draw_circle(
                x + half, y + half, self.config.point_radius, color
            )

    def _draw_maze(self) -> None:
        """Draw the maze, the legend, the controls and maybe the path."""
        self._draw_maze_base()
        self._draw_maze_walls()
        self._draw_marks()
        self._draw_controls()
        if self.config.is_path_on:
            self._show_path(self.config.theme.path_color)

    def _draw_text(self, x: int, y: int, text: str) -> None:
        """Write ``text`` at ``(x, y)`` in the theme's text colour."""
        self.mlx.mlx_string_put(
            self.mlx_ptr,
            self.win_ptr,
            x,
            y,
            self.config.theme.text_color,
            text
        )

    def _draw_controls(self) -> None:
        """List the keyboard controls under the legend."""
        mark: int = self.config.mark_size
        for index, text in enumerate(CONTROLS):
            self._draw_text(mark, mark * (10 + 2 * index), text)

    def _draw_mark(self, x: int, y: int, color: int) -> None:
        """Draw a small framed colour swatch for the legend."""
        mark: int = self.config.mark_size
        self._draw_rectangle(x, y, mark, mark, color)
        self._draw_horizontal_wall(x, y, mark)
        self._draw_vertical_wall(x, y, mark)
        self._draw_horizontal_wall(x, y + mark, mark)
        self._draw_vertical_wall(x + mark, y, mark)

    def _draw_marks(self) -> None:
        """Draw the colour legend in the top-left corner."""
        theme: Theme = self.config.theme
        mark: int = self.config.mark_size
        legend: list[tuple[int, str]] = [
            (theme.entry_color, "Entry"),
            (theme.exit_color, "Exit"),
            (theme.logo_color, "Logo"),
            (theme.path_color, "Path"),
        ]
        for index, (color, label) in enumerate(legend):
            y: int = mark * (1 + 2 * index)
            self._draw_mark(mark, y, color)
            self._draw_text(mark * 2 + 8, y, label)

from mlx import Mlx
from enum import IntEnum
import random
from mazegen.maze import Maze
from mazegen.maze_grid import Wall


class Key(IntEnum):
    ESCAPE = 0xFF1B
    P = 0x70
    R = 0x72
    C = 0x63


class MazeVisualizer:
    def __init__(self, maze: Maze) -> None:
        self.maze = maze
        self.mlx = Mlx()
        self.config = VisualizerConfig()
        self._setup_visualizer()
        self._setup_maze()

    def _setup_visualizer(self) -> None:
        self.mlx_ptr = self.mlx.mlx_init()
        (
            ret,
            self.config.window_width,
            self.config.window_height
        ) = self.mlx.mlx_get_screen_size(self.mlx_ptr)
        self.config.window_height = int(self.config.window_height * 0.9 - 27)
        self.win_ptr = self.mlx.mlx_new_window(
            self.mlx_ptr,
            self.config.window_width,
            self.config.window_height,
            self.config.window_title
        )
        self._register_event()

    def _setup_maze(self) -> None:
        self._set_cell_size()
        self._set_maze_pos()
        self._set_point_radius()

    def run(self) -> None:
        self._draw_maze(self.config.maze_pos)
        self.mlx.mlx_loop(self.mlx_ptr)
        self._cleanup()

    def close(self, data: object = None) -> None:
        self.mlx.mlx_loop_exit(self.mlx_ptr)

    def _handle_key(self, key: int, data: object = None) -> None:
        if key == Key.ESCAPE:
            self.close()
        if key == Key.P:
            if self.config.is_path_on:
                self._show_path(
                    self.config.maze_pos,
                    self.config.theme.base_color
                )
                self.config.is_path_on = False
            else:
                self._show_path(
                    self.config.maze_pos,
                    self.config.theme.path_color
                )
                self.config.is_path_on = True
        if key == Key.R:
            self.maze.update_user_config({"seed": random.randint(1, 1000)})
            self.maze.update_maze()
            self.mlx.mlx_clear_window(self.mlx_ptr, self.win_ptr)
            self._draw_maze(self.config.maze_pos)
        if key == Key.C:
            self._change_theme()
            self.mlx.mlx_clear_window(self.mlx_ptr, self.win_ptr)
            self._draw_maze(self.config.maze_pos)

    def _change_theme(self) -> None:
        if self.config.theme_index + 1 < len(AVAILABLE_THEMES):
            self.config.theme_index += 1
        else:
            self.config.theme_index = 0
        self.config.theme = AVAILABLE_THEMES[self.config.theme_index]

    def _register_event(self) -> None:
        self.mlx.mlx_key_hook(self.win_ptr, self._handle_key, None)
        self.mlx.mlx_hook(self.win_ptr, 33, 0, self.close, None)

    def _cleanup(self) -> None:
        self.mlx.mlx_release(self.mlx_ptr)

    def _set_cell_size(self) -> None:
        cell_width: int = int(
            (self.config.window_width - self.config.lr_border_size * 2)
            / self.maze.grid.width
        )
        cell_height: int = int(
            (self.config.window_height - self.config.tb_border_size * 2)
            / self.maze.grid.height
        )
        if cell_width < cell_height:
            self.config.cell_size = cell_width
        else:
            self.config.cell_size = cell_height

    def _set_point_radius(self) -> None:
        self.config.point_radius = int(
            (self.config.cell_size - self.config.wall_thickness * 6)
            / 2
        )

    def _set_maze_pos(self) -> None:
        self.config.maze_pos = (
            (
                self.config.window_height
                - (self.maze.grid.height * self.config.cell_size)
            ) // 2,
            (
                self.config.window_width
                - (self.maze.grid.width * self.config.cell_size)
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
        for py in range(y, y + height):
            for px in range(x, x + width):
                self.mlx.mlx_pixel_put(
                    self.mlx_ptr,
                    self.win_ptr,
                    px,
                    py,
                    color
                )

    def _draw_circle(
        self,
        cx: int,
        cy: int,
        radius: int,
        color: int
    ) -> None:
        for py in range(cy - radius, cy + radius + 1):
            for px in range(cx - radius, cx + radius + 1):
                dx: int = px - cx
                dy: int = py - cy
                if dx**2 + dy**2 <= radius**2:
                    self.mlx.mlx_pixel_put(
                        self.mlx_ptr,
                        self.win_ptr,
                        px,
                        py,
                        color
                    )

    def _draw_cell(
        self,
        x: int,
        y: int,
        color: int
    ) -> None:
        self._draw_rectangle(
            x,
            y,
            self.config.cell_size,
            self.config.cell_size,
            color
        )

    def _draw_gate(
        self,
        x: int,
        y: int,
        color: int
    ) -> None:
        self._draw_rectangle(
            x + self.config.wall_thickness,
            y + self.config.wall_thickness,
            self.config.cell_size - self.config.wall_thickness,
            self.config.cell_size - self.config.wall_thickness,
            color
        )

    def _draw_horizontal_wall(
        self,
        x: int,
        y: int,
        size: int
    ) -> None:
        self._draw_rectangle(
            x,
            y,
            size + self.config.wall_thickness,
            self.config.wall_thickness,
            self.config.theme.wall_color
        )

    def _draw_vertical_wall(
        self,
        x: int,
        y: int,
        size: int
    ) -> None:
        self._draw_rectangle(
            x,
            y,
            self.config.wall_thickness,
            size + self.config.wall_thickness,
            self.config.theme.wall_color
        )

    def _draw_maze_base(self, pos: tuple[int, int]) -> None:
        y: int = pos[0]
        for rows in self.maze.grid.cells:
            x = pos[1]
            for cell in rows:
                if cell.blocked:
                    self._draw_cell(x, y, self.config.theme.logo_color)
                else:
                    self._draw_cell(x, y, self.config.theme.base_color)
                if cell.entry:
                    self._draw_gate(x, y, self.config.theme.entry_color)
                elif cell.exit:
                    self._draw_gate(x, y, self.config.theme.exit_color)
                x += self.config.cell_size
            y += self.config.cell_size

    def _draw_maze_walls(self, pos: tuple[int, int]) -> None:
        y: int = pos[0]
        for rows in self.maze.grid.cells:
            x = pos[1]
            for cell in rows:
                if cell.is_wall_up(Wall.NORTH):
                    self._draw_horizontal_wall(x, y, self.config.cell_size)
                if cell.is_wall_up(Wall.WEST):
                    self._draw_vertical_wall(x, y, self.config.cell_size)
                if cell.is_wall_up(Wall.SOUTH):
                    self._draw_horizontal_wall(
                        x,
                        y + self.config.cell_size,
                        self.config.cell_size
                    )
                if cell.is_wall_up(Wall.EAST):
                    self._draw_vertical_wall(
                        x + self.config.cell_size,
                        y,
                        self.config.cell_size
                    )
                x += self.config.cell_size
            y += self.config.cell_size

    def _show_path(self, pos: tuple[int, int], color: int) -> None:
        x: int = pos[1]
        y: int = pos[0]
        for cell in self.maze.solver.solution_path:
            if not cell.entry and not cell.exit:
                self._draw_circle(
                    int(
                        x
                        + self.config.cell_size * cell.pos[0]
                        + self.config.cell_size / 2
                    ),
                    int(
                        y
                        + self.config.cell_size * cell.pos[1]
                        + self.config.cell_size / 2
                    ),
                    self.config.point_radius,
                    color
                )

    def _draw_maze(self, pos: tuple[int, int]) -> None:
        self._draw_maze_base(pos)
        self._draw_maze_walls(pos)
        self._draw_marks()
        self._draw_controls()
        self._show_path(pos, self.config.theme.path_color)

    def _draw_controls(self) -> None:
        self.mlx.mlx_string_put(
            self.mlx_ptr,
            self.win_ptr,
            self.config.mark_size,
            self.config.mark_size * 10,
            self.config.theme.text_color,
            "[R] Regenerate maze"
        )
        self.mlx.mlx_string_put(
            self.mlx_ptr,
            self.win_ptr,
            self.config.mark_size,
            self.config.mark_size * 12,
            self.config.theme.text_color,
            "[P] Show / hide path"
        )
        self.mlx.mlx_string_put(
            self.mlx_ptr,
            self.win_ptr,
            self.config.mark_size,
            self.config.mark_size * 14,
            self.config.theme.text_color,
            "[C] Change theme"
        )
        self.mlx.mlx_string_put(
            self.mlx_ptr,
            self.win_ptr,
            self.config.mark_size,
            self.config.mark_size * 16,
            self.config.theme.text_color,
            "[ESC] Quit"
        )

    def _draw_mark(self, x: int, y: int, color: int) -> None:
        self._draw_rectangle(
            x,
            y,
            self.config.mark_size,
            self.config.mark_size,
            color
        )
        self._draw_horizontal_wall(x, y, self.config.mark_size)
        self._draw_vertical_wall(x, y, self.config.mark_size)
        self._draw_horizontal_wall(
            x,
            y + self.config.mark_size,
            self.config.mark_size
        )
        self._draw_vertical_wall(
            x + self.config.mark_size,
            y,
            self.config.mark_size
        )

    def _draw_marks(self) -> None:
        self._draw_mark(
            self.config.mark_size,
            self.config.mark_size,
            self.config.theme.entry_color
        )
        self.mlx.mlx_string_put(
            self.mlx_ptr,
            self.win_ptr,
            self.config.mark_size * 2 + 8,
            self.config.mark_size,
            self.config.theme.text_color,
            "Entry"
        )
        self._draw_mark(
            self.config.mark_size,
            self.config.mark_size * 3,
            self.config.theme.exit_color
        )
        self.mlx.mlx_string_put(
            self.mlx_ptr,
            self.win_ptr,
            self.config.mark_size * 2 + 8,
            self.config.mark_size * 3,
            self.config.theme.text_color,
            "Exit"
        )
        self._draw_mark(
            self.config.mark_size,
            self.config.mark_size * 5,
            self.config.theme.logo_color
        )
        self.mlx.mlx_string_put(
            self.mlx_ptr,
            self.win_ptr,
            self.config.mark_size * 2 + 8,
            self.config.mark_size * 5,
            self.config.theme.text_color,
            "Logo"
        )
        self._draw_mark(
            self.config.mark_size,
            self.config.mark_size * 7,
            self.config.theme.path_color
        )
        self.mlx.mlx_string_put(
            self.mlx_ptr,
            self.win_ptr,
            self.config.mark_size * 2 + 8,
            self.config.mark_size * 7,
            self.config.theme.text_color,
            "Path"
        )


class Theme:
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
        self.name = name
        self.path_color = path_color
        self.logo_color = logo_color
        self.entry_color = entry_color
        self.exit_color = exit_color
        self.wall_color = wall_color
        self.text_color = text_color
        self.base_color = base_color


class VisualizerConfig:
    def __init__(self) -> None:
        self.window_width: int = 1000
        self.window_height: int = 600
        self.tb_border_size: int = 50
        self.lr_border_size: int = 250
        self.cell_size: int = 30
        self.mark_size: int = 30
        self.wall_thickness: int = 1
        self.maze_pos: tuple[int, int] = (0, 0)
        self.point_radius: int = 1
        self.is_path_on: bool = True
        self.window_title: str = "A_maze_ing"
        self.theme_index: int = 0
        self.theme: Theme = AVAILABLE_THEMES[self.theme_index]


AVAILABLE_THEMES = [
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

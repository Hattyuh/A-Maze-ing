from maze import Maze
from maze_grid import Wall
from mlx import Mlx
from enum import IntEnum



class Key(IntEnum):
    ESCAPE = 0xFF1B
    ENTER = 0xFF0D
    BACK = 0xFF08
    LEFT = 0xFF51
    UP = 0xFF52
    RIGHT = 0xFF53
    DOWN = 0xFF54


class MazeVisualizer:
    def __init__(self, maze: Maze) -> None:
        self.maze = maze
        self.mlx = Mlx()
        self.config = VisualizerConfig()
        self._setup_visualizer()
        self._setup_maze()

    def _setup_visualizer(self) -> None:
        self.mlx_ptr = self.mlx.mlx_init()
        self.win_ptr = self.mlx.mlx_new_window(
            self.mlx_ptr,
            self.config.window_width,
            self.config.window_height,
            self.config.window_title
        )
        self.img_ptr = self.mlx.mlx_new_image(
            self.mlx_ptr,
            width=100,
            height=100
        )
        self._register_image()
        self._register_event()

    def _setup_maze(self) -> None:
        self._set_cell_size()
        self._set_maze_pos()
        self._set_point_radius()
        print("Maze is set up:")
        print("Window width:", self.config.window_width)
        print("Window height:", self.config.window_height)
        print("Maze width:", self.maze.grid.width)
        print("Maze height:", self.maze.grid.height)
        print("Cell size:", self.config.cell_size)
        print("Maze pos:", self.config.maze_pos)
        print("Point radius", self.config.point_radius)

    def _register_image(self) -> None:
        self.pixels, self.bits_per_pixel, self.size_line, self.pixel_format = self.mlx.mlx_get_data_addr(self.img_ptr)
        print("Registered image:")
        print(self.bits_per_pixel)
        print(self.size_line)
        print(self.pixel_format)
        print(len(self.pixels))
        print(self.pixels.format)

    def _put_pixel(self, x: int, y: int, color: int) -> None:
        pass

    def run(self) -> None:
        self.mlx.mlx_loop(self.mlx_ptr)
        self._cleanup()

    def close(self) -> None:
        self.mlx.mlx_loop_exit(self.mlx_ptr)

    def _handle_key(self, key: int, data: object = None) -> None:
        self.mlx.mlx_clear_window(self.mlx_ptr, self.win_ptr)
        if key == Key.ESCAPE:
            print(key)
            self.close()
        if key == Key.UP:
            print(key)
        if key == Key.RIGHT:
            print(key, "path")
            self._draw_rectangle(100, 100, 100, 100, self.config.path_color)
        if key == Key.DOWN:
            print(key, "logo")
            self._draw_maze(self.config.maze_pos)
        if key == Key.LEFT:
            print(key, "wall")
            self.mlx.mlx_string_put(self.mlx_ptr, self.win_ptr, 20, 20, self.config.wall_color, "A_maze_ing!")
        if key == Key.ENTER:
            print(key, "base")
            self.mlx.mlx_string_put(self.mlx_ptr, self.win_ptr, 20, 20, self.config.base_color, "A_maze_ing!")
        if key == Key.BACK:
            print(key, "window")
            self.mlx.mlx_string_put(self.mlx_ptr, self.win_ptr, 20, 20, self.config.window_color, "A_maze_ing!")

    def _register_event(self) -> None:
        self.mlx.mlx_key_hook(self.win_ptr, self._handle_key, None)

    def _cleanup(self) -> None:
        self.mlx.mlx_release(self.mlx_ptr)

    def _set_cell_size(self) -> None:
        cell_width: int = int((self.config.window_width - self.config.border_size * 2) / self.maze.grid.width)
        cell_height: int = int((self.config.window_height - self.config.border_size * 2) / self.maze.grid.height)
        if cell_width < cell_height:
            self.config.cell_size = cell_width
        else:
            self.config.cell_size = cell_height

    def _set_point_radius(self) -> None:
        self.config.point_radius = int((self.config.cell_size - self.config.wall_thickness * 6) / 2)

    def _set_maze_pos(self) -> None:
        self.config.maze_pos =(
                int((self.config.window_height - (self.maze.grid.height * self.config.cell_size)) / 2),
                int((self.config.window_width - (self.maze.grid.width * self.config.cell_size)) / 2)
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
        self._draw_rectangle(x, y, self.config.cell_size, self.config.cell_size, color)

    def _draw_horizontal_wall(
        self,
        x: int,
        y: int
    ) -> None:
        self._draw_rectangle(x, y, self.config.cell_size + self.config.wall_thickness, self.config.wall_thickness, self.config.wall_color)

    def _draw_vertical_wall(
        self,
        x: int,
        y: int
    ) -> None:
        self._draw_rectangle(x, y, self.config.wall_thickness, self.config.cell_size + self.config.wall_thickness, self.config.wall_color)
    
    def _draw_maze_base(self, pos: tuple[int, int]) -> None:
        y: int = pos[0]
        for rows in self.maze.grid.cells:
            x = pos[1]
            for cell in rows:
                if cell.blocked:
                    self._draw_cell(x, y, self.config.logo_color)
                else:
                    self._draw_cell(x, y, self.config.base_color)
                if cell.entry:
                    self._draw_circle(
                        int(x + self.config.cell_size / 2),
                        int(y + self.config.cell_size / 2),
                        self.config.point_radius,
                        self.config.entry_color
                    )
                elif cell.exit:
                    self._draw_circle(
                        int(x + self.config.cell_size / 2),
                        int(y + self.config.cell_size / 2),
                        self.config.point_radius,
                        self.config.exit_color
                    )
                x += self.config.cell_size
            y += self.config.cell_size
    
    def _draw_maze_walls(self, pos: tuple[int, int]) -> None:
        y: int = pos[0]
        for rows in self.maze.grid.cells:
            x = pos[1]
            for cell in rows:
                if cell.is_wall_up(Wall.NORTH):
                    self._draw_horizontal_wall(x, y)
                if cell.is_wall_up(Wall.WEST):
                    self._draw_vertical_wall(x, y)
                if cell.is_wall_up(Wall.SOUTH):
                    self._draw_horizontal_wall(x, y + self.config.cell_size)
                if cell.is_wall_up(Wall.EAST):
                    self._draw_vertical_wall(x + self.config.cell_size, y)
                x += self.config.cell_size
            y += self.config.cell_size


    def _draw_maze(self, pos: tuple[int, int]) -> None:
        self._draw_maze_base(pos)
        self._draw_maze_walls(pos)


class VisualizerConfig:
    def __init__(self) -> None:
        self.window_width = 1000
        self.window_height = 600
        self.border_size = 50
        self.cell_size = 30
        self.wall_thickness = 3
        self.maze_pos = (0,0)
        self.point_radius = 1
        self.window_title = "A_maze_ing"
        self.path_color = 0xFF2257FF
        self.logo_color = 0xFFAEAB76
        self.entry_color = 0xFF76ABAE
        self.exit_color = 0xFFFF5722
        self.wall_color = 0xFFDDE8EF
        self.base_color = 0xFF413830
        self.window_color = 0xFF413830




def mymouse(button, x, y, mystuff):
    print(f"Got mouse event! button {button} at {x},{y}.")


def mykey(keynum, mystuff):
    print(f"Got key {keynum}, and got my stuff back:")
    print(mystuff)
    if keynum == 32:
        m.mlx_mouse_hook(win_ptr, None, None)


def gere_close(dummy):
    m.mlx_loop_exit(mlx_ptr)


def test()-> None:
    m = Mlx()
    mlx_ptr = m.mlx_init()
    win_ptr = m.mlx_new_window(mlx_ptr, 200, 200, "win title")
    m.mlx_clear_window(mlx_ptr, win_ptr)
    m.mlx_string_put(mlx_ptr, win_ptr, 20, 20, 255, "Hello PyMlx!")
    (ret, w, h) = m.mlx_get_screen_size(mlx_ptr)
    print(f"Got screen size: {w} x {h} .")

    stuff = [1, 2]
    m.mlx_mouse_hook(win_ptr, mymouse, None)
    m.mlx_key_hook(win_ptr, mykey, stuff)
    m.mlx_hook(win_ptr, 33, 0, gere_close, None)

    m.mlx_loop(mlx_ptr)



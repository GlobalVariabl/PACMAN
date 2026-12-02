"""Minimal Pac-Man.
source .venv/bin/activate
Run:  python3 pac-man.py
Keys: arrows or WASD to move, ESC to quit.

How this file is organised (read it top to bottom):
    1. Settings       - numbers and colours you can tweak
    2. Maze loading   - turns the A-Maze-ing package output into tiles
    3. Game objects   - Maze, Player, Ghost
    4. Game           - the main loop: events -> update -> draw
"""
import random
import sys

import pygame
from mazegenerator import MazeGenerator

# A position is a pair (x, y): x grows to the right, y grows downward.
Position = tuple[int, int]


# ======================================================================
# 1. SETTINGS
# ======================================================================
TILE_SIZE = 24            # pixels per tile
HUD_HEIGHT = 140           # pixels reserved on top for score and lives

MAZE_WIDTH = 15           # maze size, in generator cells
MAZE_HEIGHT = 11
FIRST_SEED = 42           # level 1 always uses the same maze

START_LIVES = 3
POINTS_PER_PACGUM = 10
PLAYER_DELAY_MS = 150     # the player moves one tile every 150 ms
GHOST_DELAY_MS = 220      # ghosts are a bit slower than the player
GHOST_CHASE_CHANCE = 0.75  # else the ghost moves randomly

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (33, 33, 222)
YELLOW = (255, 255, 0)
PACGUM_COLOR = (255, 200, 150)
GHOST_COLORS = [(255, 0, 0), (255, 184, 255), (0, 255, 255), (255, 184, 82)]

# Game states
PLAYING = "playing"
WON = "won"
LOST = "lost"

# Directions as (dx, dy)
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
ALL_DIRECTIONS = [UP, RIGHT, DOWN, LEFT]

KEY_TO_DIRECTION = {
    pygame.K_UP: UP, pygame.K_w: UP,
    pygame.K_DOWN: DOWN, pygame.K_s: DOWN,
    pygame.K_LEFT: LEFT, pygame.K_a: LEFT,
    pygame.K_RIGHT: RIGHT, pygame.K_d: RIGHT,
}

# How the A-Maze-ing package stores walls: one number per cell,
# each wall is one bit. A cell with all 4 walls (15) is part of the "42".
NORTH_WALL = 1
EAST_WALL = 2
SOUTH_WALL = 4
WEST_WALL = 8
CLOSED_CELL = 15


# ======================================================================
# 2. MAZE LOADING
# ======================================================================
# The package gives us "cells with walls". The game wants "tiles"
# (wall tile or corridor tile). We convert one into the other:
#
#   cell (x, y)              -> corridor tile (2x+1, 2y+1)
#   open wall between cells  -> corridor tile between the two cells
#   everything else          -> wall tile
#
# so a 15x11 cell maze becomes a 31x23 tile grid.
#
# Tile characters:  '#' wall   '.' pacgum   'P' player   'G' ghost
class MazeError(Exception):
    """Raised when the maze generator fails or returns unusable data."""


def add_positions(a: Position, b: Position) -> Position:
    """Return a + b, e.g. a position plus a direction."""
    return (a[0] + b[0], a[1] + b[1])


def distance(a: Position, b: Position) -> int:
    """Return how many tiles apart a and b are (ignoring walls)."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def cells_to_tiles(wall_grid: list[list[int]]) -> list[list[str]]:
    """Convert the generator's cell grid into a grid of tile characters."""
    cells_high = len(wall_grid)
    cells_wide = len(wall_grid[0])
    tiles = [["#"] * (cells_wide * 2 + 1) for _ in range(cells_high * 2 + 1)]

    for cell_y in range(cells_high):
        for cell_x in range(cells_wide):
            walls = wall_grid[cell_y][cell_x]
            if walls == CLOSED_CELL:
                continue                      # part of the "42": stays wall
            tile_x = cell_x * 2 + 1
            tile_y = cell_y * 2 + 1
            tiles[tile_y][tile_x] = "."       # the cell itself
            if not walls & EAST_WALL and cell_x + 1 < cells_wide:
                tiles[tile_y][tile_x + 1] = "."   # open door to the east
            if not walls & SOUTH_WALL and cell_y + 1 < cells_high:
                tiles[tile_y + 1][tile_x] = "."   # open door to the south
    return tiles


def find_reachable(tiles: list[list[str]], start: Position) -> set[Position]:
    """Return every corridor tile you can walk to from `start`."""
    reachable = {start}
    to_visit = [start]
    while to_visit:
        current = to_visit.pop()
        for direction in ALL_DIRECTIONS:
            x, y = add_positions(current, direction)
            if tiles[y][x] == "." and (x, y) not in reachable:
                reachable.add((x, y))
                to_visit.append((x, y))
    return reachable


def place_starting_positions(tiles: list[list[str]],
                             reachable: set[Position]) -> None:
    """Put a ghost in each corner and the player closest to the centre."""
    height = len(tiles)
    width = len(tiles[0])
    corners = [(1, 1), (width - 2, 1), (1, height - 2),
               (width - 2, height - 2)]
    for x, y in corners:
        tiles[y][x] = "G"

    centre = (width // 2, height // 2)
    best = (1, 1)
    best_distance = width + height
    for x, y in reachable:
        if tiles[y][x] == "." and distance((x, y), centre) < best_distance:
            best = (x, y)
            best_distance = distance((x, y), centre)
    tiles[best[1]][best[0]] = "P"


def build_layout(cells_wide: int, cells_high: int, seed: int) -> list[str]:
    """Generate a maze and return it as rows of tile characters."""
    try:
        generator = MazeGenerator(size=(cells_wide, cells_high),
                                  perfect=False, seed=seed)
        tiles = cells_to_tiles(generator.maze)
        reachable = find_reachable(tiles, (1, 1))
    except Exception as error:   # their package: never let it crash us
        raise MazeError(f"maze generator failed: {error}") from error

    # Wall off anything we cannot reach, so no pacgum is uncollectable.
    for y, row in enumerate(tiles):
        for x, tile in enumerate(row):
            if tile == "." and (x, y) not in reachable:
                tiles[y][x] = "#"

    place_starting_positions(tiles, reachable)
    return ["".join(row) for row in tiles]


# ======================================================================
# 3. GAME OBJECTS
# ======================================================================
class Maze:
    """The level: where the walls and the pacgums are."""

    def __init__(self, layout: list[str]) -> None:
        """Read the tile characters and remember what is where."""
        self.width = len(layout[0])
        self.height = len(layout)
        self.walls: set[Position] = set()
        self.pacgums: set[Position] = set()
        self.player_start: Position = (1, 1)
        self.ghost_starts: list[Position] = []

        for y, row in enumerate(layout):
            for x, tile in enumerate(row):
                if tile == "#":
                    self.walls.add((x, y))
                elif tile == "P":
                    self.player_start = (x, y)
                elif tile == "G":
                    self.ghost_starts.append((x, y))
                else:
                    self.pacgums.add((x, y))

    def is_free(self, position: Position) -> bool:
        """Return True if a character can stand on this tile."""
        return position not in self.walls


class Player:
    """Pac-Man. Keeps moving until it hits a wall."""

    def __init__(self, start: Position) -> None:
        """Stand still on the start tile."""
        self.start = start
        self.position = start
        self.direction = (0, 0)        # where we are moving now
        self.wanted_direction = (0, 0)  # where the player pressed last

    def move(self, maze: Maze) -> None:
        """Move one tile. Turn first if the wanted direction is open."""
        turn_to = add_positions(self.position, self.wanted_direction)
        if maze.is_free(turn_to):
            self.direction = self.wanted_direction

        ahead = add_positions(self.position, self.direction)
        if maze.is_free(ahead):
            self.position = ahead


class Ghost:
    """A ghost: usually walks toward the player, sometimes at random."""

    def __init__(self, start: Position) -> None:
        """Stand on the start tile (a corner)."""
        self.start = start
        self.position = start
        # Own random generator: the maze package re-seeds the global one.
        self.rng = random.Random()

    def move(self, maze: Maze, target: Position) -> None:
        """Move one tile, usually in the direction of `target`."""
        neighbours = [add_positions(self.position, d)
                      for d in ALL_DIRECTIONS]
        open_tiles = [tile for tile in neighbours if maze.is_free(tile)]
        if not open_tiles:
            return

        if self.rng.random() < GHOST_CHASE_CHANCE:
            self.position = self.closest_to(open_tiles, target)
        else:
            self.position = self.rng.choice(open_tiles)

    @staticmethod
    def closest_to(tiles: list[Position], target: Position) -> Position:
        """Return the tile that is nearest to `target`."""
        best = tiles[0]
        for tile in tiles:
            if distance(tile, target) < distance(best, target):
                best = tile
        return best


# ======================================================================
# 4. GAME
# ======================================================================
class Game:
    """Owns the window and the game state, and runs the main loop."""

    def __init__(self) -> None:
        """Open the window and set up a new game."""
        pygame.init()
        self.maze = Maze(build_layout(MAZE_WIDTH, MAZE_HEIGHT, FIRST_SEED))
        window_size = (self.maze.width * TILE_SIZE,
                       self.maze.height * TILE_SIZE + HUD_HEIGHT)
        self.screen = pygame.display.set_mode(window_size)
        pygame.display.set_caption("Pac-Man")
        self.font = pygame.font.SysFont(None, 28)
        self.clock = pygame.time.Clock()

        self.player = Player(self.maze.player_start)
        self.ghosts = [Ghost(start) for start in self.maze.ghost_starts]
        self.score = 0
        self.lives = START_LIVES
        self.state = PLAYING
        self.player_timer = 0   # ms since the player last moved
        self.ghost_timer = 0    # ms since the ghosts last moved

    # ---- main loop -----------------------------------------------------
    def run(self) -> None:
        """Repeat forever: read input, update the game, draw a frame."""
        running = True
        while running:
            elapsed_ms = self.clock.tick(60)   # also caps us at 60 FPS
            running = self.handle_events()
            self.update(elapsed_ms)
            self.draw()
        pygame.quit()

    def handle_events(self) -> bool:
        """Read the keyboard. Return False when the user wants to quit."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                if event.key in KEY_TO_DIRECTION:
                    self.player.wanted_direction = KEY_TO_DIRECTION[event.key]
        return True

    # ---- game rules ----------------------------------------------------
    def update(self, elapsed_ms: int) -> None:
        """Move the player and ghosts when their timers are up."""
        if self.state != PLAYING:
            return

        self.player_timer += elapsed_ms
        if self.player_timer >= PLAYER_DELAY_MS:
            self.player_timer -= PLAYER_DELAY_MS
            self.player.move(self.maze)
            self.check_collisions()

        self.ghost_timer += elapsed_ms
        if self.state == PLAYING and self.ghost_timer >= GHOST_DELAY_MS:
            self.ghost_timer -= GHOST_DELAY_MS
            for ghost in self.ghosts:
                ghost.move(self.maze, self.player.position)
            self.check_collisions()

    def check_collisions(self) -> None:
        """Eat a pacgum, get caught by a ghost, or win the level."""
        if self.player.position in self.maze.pacgums:
            self.maze.pacgums.remove(self.player.position)
            self.score += POINTS_PER_PACGUM

        touched = any(g.position == self.player.position
                      for g in self.ghosts)
        if touched:
            self.lose_life()
        elif not self.maze.pacgums:
            self.state = WON

    def lose_life(self) -> None:
        """Take a life, then send everyone back to their start tile."""
        self.lives -= 1
        if self.lives <= 0:
            self.state = LOST
            return
        self.player.position = self.player.start
        self.player.direction = (0, 0)
        self.player.wanted_direction = (0, 0)
        for ghost in self.ghosts:
            ghost.position = ghost.start

    # ---- drawing -------------------------------------------------------
    def draw(self) -> None:
        """Draw one frame."""
        self.screen.fill(BLACK)
        self.draw_hud()
        self.draw_maze()
        self.draw_characters()
        if self.state != PLAYING:
            self.draw_end_message()
        pygame.display.flip()   # show what we just drew

    def tile_to_corner(self, tile: Position) -> Position:
        """Return the top-left pixel of a tile."""
        return (tile[0] * TILE_SIZE, tile[1] * TILE_SIZE + HUD_HEIGHT)

    def tile_to_center(self, tile: Position) -> Position:
        """Return the centre pixel of a tile."""
        x, y = self.tile_to_corner(tile)
        return (x + TILE_SIZE // 2, y + TILE_SIZE // 2)

    def draw_hud(self) -> None:
        """Draw the score and the lives at the top."""
        text = f"Score {self.score}    Lives {self.lives}"
        self.screen.blit(self.font.render(text, True, WHITE), (10, 10))

    def draw_maze(self) -> None:
        """Draw the walls and the pacgums."""
        for wall in self.maze.walls:
            x, y = self.tile_to_corner(wall)
            pygame.draw.rect(self.screen, BLUE,
                             (x, y, TILE_SIZE, TILE_SIZE))
        for pacgum in self.maze.pacgums:
            pygame.draw.circle(self.screen, PACGUM_COLOR,
                               self.tile_to_center(pacgum), 3)

    def draw_characters(self) -> None:
        """Draw Pac-Man and the ghosts as coloured circles."""
        radius = TILE_SIZE // 2 - 3
        pygame.draw.circle(self.screen, YELLOW,
                           self.tile_to_center(self.player.position), radius)
        for ghost, color in zip(self.ghosts, GHOST_COLORS):
            pygame.draw.circle(self.screen, color,
                               self.tile_to_center(ghost.position), radius)

    def draw_end_message(self) -> None:
        """Write the result in the middle of the screen."""
        result = "YOU WIN!" if self.state == WON else "GAME OVER"
        text = self.font.render(f"{result}  (ESC to quit)", True, WHITE)
        middle = self.screen.get_rect().center
        self.screen.blit(text, text.get_rect(center=middle))


def main() -> int:
    """Start the game. Return 0 on success, 1 on a clean error."""
    try:
        Game().run()
    except (pygame.error, MazeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())




# pac-man.py
# │
# ├── 1. SETTINGS ............ constants only (sizes, speeds, colours, keys)
# │
# ├── 2. MAZE LOADING ........ turns the A-Maze-ing package output into tiles
# │   ├── MazeError
# │   ├── add_positions(a, b) ......... position + direction
# │   ├── distance(a, b) .............. how far apart two tiles are
# │   ├── cells_to_tiles(wall_grid) ... cell grid → tile grid ('#' and '.')
# │   ├── find_reachable(tiles, start)  flood fill: which tiles can be walked to
# │   ├── place_starting_positions .... ghosts in corners, 'P' near the centre
# │   └── build_layout(w, h, seed) .... runs the four steps above in order
# │
# ├── 3. GAME OBJECTS
# │   ├── Maze ... walls, pacgums, start positions
# │   │   └── is_free(position)
# │   ├── Player
# │   │   └── move(maze) ........ turn if possible, then go straight
# │   └── Ghost
# │       ├── move(maze, target)  75% toward the player, else random
# │       └── closest_to(tiles, target)
# │
# ├── 4. GAME
# │   ├── __init__ ........ window, maze, player, ghosts, score, lives
# │   ├── run ............. the main loop
# │   ├── handle_events ... keyboard and window close
# │   ├── update .......... timers decide who moves
# │   ├── check_collisions  eat pacgum / touched by ghost / win
# │   ├── lose_life
# │   └── draw
# │       ├── draw_hud
# │       ├── draw_maze
# │       ├── draw_characters
# │       └── draw_end_message
# │
# └── main() → Game().run()    (the only place that catches errors)


# A. Startup (runs once)

# if __name__ == "__main__"
# └─ main()
#    └─ Game()                          → Game.__init__
#       ├─ build_layout(15, 11, 42)
#       │  ├─ MazeGenerator(...)        (the A-Maze-ing package)
#       │  ├─ cells_to_tiles(grid)
#       │  ├─ find_reachable(tiles, (1, 1))
#       │  │  └─ add_positions(...)     (once per direction)
#       │  └─ place_starting_positions(tiles, reachable)
#       │     └─ distance(...)          (once per reachable tile)
#       ├─ Maze(layout)                 → Maze.__init__
#       ├─ Player(start)                → Player.__init__
#       └─ Ghost(start)  ×4             → Ghost.__init__


# B. Main loop (repeats about 60 times per second)
#    └─ Game.run()
#       └─ while running:
#          ├─ 1. handle_events()
#          │
#          ├─ 2. update(elapsed_ms)
#          │  ├─ player.move(maze)               (every 150 ms)
#          │  │  ├─ add_positions(...)
#          │  │  └─ maze.is_free(...)            (twice)
#          │  ├─ check_collisions()
#          │  │  └─ lose_life()                  (only if a ghost touched you)
#          │  ├─ ghost.move(maze, target)        (every 220 ms, for each ghost)
#          │  │  ├─ add_positions(...)           (4 times)
#          │  │  ├─ maze.is_free(...)            (4 times)
#          │  │  └─ closest_to(tiles, target)    (75% of the time)
#          │  │     └─ distance(...)
#          │  └─ check_collisions()
#          │     └─ lose_life()                  (only if a ghost touched you)
#          │
#          └─ 3. draw()
#             ├─ draw_hud()
#             ├─ draw_maze()
#             │  ├─ tile_to_corner(...)          (for each wall)
#             │  └─ tile_to_center(...)          (for each pacgum)
#             │     └─ tile_to_corner(...)
#             ├─ draw_characters()
#             │  └─ tile_to_center(...)          (player and each ghost)
#             ├─ draw_end_message()              (only when WON or LOST)
#             └─ pygame.display.flip()


# C. End

#    ├─ ESC or the close button → handle_events() returns False
#    ├─ Game.run() leaves the loop → pygame.quit()
#    └─ main() returns 0 → sys.exit(0)

# If the maze generator fails


# build_layout() raises MazeError
#    → propagates out of Game.__init__ and Game.run
#    → main() catches it, prints "Error: ...", returns 1


# handle_events, update and draw are each called exactly once per loop, and always in that order.
# The helpers add_positions, distance and is_free are the most-called functions. Each is only a line or two.
# check_collisions is the only function that changes score or state. It calls lose_life only on a ghost touch.
# Maze, Player and Ghost never call draw or pygame, so you could test them without opening a window.

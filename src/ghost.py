import pygame
import sys
from maze import Maze, MAZE_GRID
import time



class Ghost():
    def __init__(self, position, image, speed, color, maze):
        self.png = image
        self.speed = speed
        self.color = color
        
        self.grid_position = position
        self.maze = maze
        self.respawn = position

        self.scared_png = pygame.image.load("../assets/ghost_eatble.png")
        self.scared_png = pygame.transform.smoothscale(self.scared_png, (24, 24))
        self.scared_start = time.perf_counter()

        self.respawn_png = pygame.image.load("../assets/ghost_respawn.png")
        self.respawn_png = pygame.transform.smoothscale(self.respawn_png, (27, 27))
        
        self.ghost_last_move = 0
        self.ghost_move_delay = 600
        self.ghost_last_intelligence = 0
        self.ghost_intelligence_delay = 500
        self.ghost_scared_time = 10

        self.just_respawned = False
        self.respawn_invicibility = 3
        self.invincible_start = 0


    

    def get_pixel_coordinates(self, x, y):
        from maze import TILE_SIZE, HUD_HEIGHT
        x = x * TILE_SIZE + TILE_SIZE // 2
        y = y * TILE_SIZE + TILE_SIZE // 2 + HUD_HEIGHT
        return (x, y)

    def display_ghost(self, screen, scared):
        x, y = self.get_pixel_coordinates(self.grid_position[1], self.grid_position[0])
        if not scared:
            image = self.png
            rect = self.png.get_rect(center=(x, y))
        else:
            image = self.scared_png
            rect = self.scared_png.get_rect(center=(x, y))
        if self.just_respawned:
            image = self.respawn_png
            rect = self.respawn_png.get_rect(center=(x, y))
        screen.blit(image, rect)

    def intelligence(self, pacman_position):
        start = self.grid_position
        target = pacman_position
        bfs = self.maze.bfs(start, target)
        self.path = bfs

    def move(self):
        if not self.path:
            return
        y, x = self.grid_position
        if self.path[0] == "s":
            y += 1
        elif self.path[0] == 'n':
            y -= 1
        elif self.path[0] == 'w':
            x -= 1
        elif self.path[0] == 'e':
            x += 1
        self.path = self.path[1:]
        self.grid_position = (y, x)

    def scared_duration_finished(self):
        if (time.perf_counter() - self.scared_start) < self.ghost_scared_time:
            return False
        else:
            return True

    def respawn_ghosts(self):
        self.grid_position = self.respawn
        self.just_respawned = True
        self.invincible_start = time.perf_counter()

    
    def update_invincibility(self):
        if self.just_respawned:
            elapsed = time.perf_counter() - self.invincible_start

            if elapsed >= self.respawn_invicibility:
                self.just_respawned = False

import pygame
from ui.screens.screen import Screen
from config import MENU_BUTTON, RESUME_BUTTON, WIDTH, HEIGHT
from ui.button import Button
from ui.images import load_image

class Paused(Screen):
    """Resume continues the same game. Menu leaves it."""

    def __init__(self, game: Screen) -> None:
        # super().__init__()
        self.game = game          # the game screen, drawn frozen behind the buttons
        self.menu_button = Button(MENU_BUTTON, (WIDTH // 2 - 10, 500))
        self.resume_button = Button(RESUME_BUTTON, (WIDTH // 2 - 10, 600))
        self.dim = pygame.Surface((WIDTH, HEIGHT))
        self.dim.set_alpha(150)   # a dark veil over the game

    def handle_event(self, event: pygame.event.Event) -> str | None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "resume_game"
        if self.resume_button.is_clicked(event):
            return "resume_game"
        if self.menu_button.is_clicked(event):
            return "menu"
        return None

    def draw(self, surface: pygame.Surface) -> None:
        self.game.draw(surface)
        surface.blit(self.dim, (0, 0))
        self.menu_button.draw(surface)
        self.resume_button.draw(surface)
import pygame

from config import LIVES3, WIDTH, HEIGHT, X_BUTTON
from ui.button import Button
from ui.images import load_image
from ui.screens.screen import Screen


class Game(Screen):
    """The game screen."""
    v = 0
    def __init__(self) -> None:
        """Load the lives picture and create the X button."""
        # super().__init__()
        self.f = 0
        self.background = load_image(LIVES3, alpha=True)
        self.logo_rect = self.background.get_rect(midtop=(900, 150))   # where it goes
        self.back_button = Button(X_BUTTON, (150, 200))

    def handle_event(self, event: pygame.event.Event) -> str | None:
        """ESC or the X button goes back to the menu."""
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "paused"
        if self.back_button.is_clicked(event):
            return "paused"
        return None

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the background, the lives picture and the X button."""
        # super().draw(surface)
        surface.blit(self.background, self.logo_rect)
        self.back_button.draw(surface)
        print('f',self.f)
        print('v',Game.v)
        Game.v+=1
        self.f+=1
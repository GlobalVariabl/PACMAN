
import pygame


from config import WON, LOSE, WIDTH, HEIGHT, SAVE_BUTTON, YELLOW, DEFAULT_NAME, MAX_NAME_LENGTH
from ui.button import Button
from ui.images import load_image
from ui.screens.screen import Screen
from ui.screens.scores_board import HighscoreStore

class Final_Score(Screen):
    """Shown when a game ends. The player types a name and saves."""

    def __init__(self, score: int, won: bool, store: HighscoreStore) -> None:
        """Build the screen for one finished game."""
        super().__init__()
        self.score = score
        self.store = store
        self.player_name = ""
        self.submitted = False      # True once the name was saved
        self.message = ""           # "Score saved!" or an error
        self.font = pygame.font.Font(None, 72)
        self.input_font = pygame.font.Font(None, 98)
        middle = WIDTH // 2
        
        if won:
            picture = WON
        else:
            picture = LOSE
        
        
        # A full-screen picture that already contains the title and boxes.
        self.result_background = load_image(picture)
        self.result_rect = self.result_background.get_rect(
            midtop=(WIDTH // 2, 50))
            

        # The score is a number, so we must draw it ourselves.
        # Change 450 to match your picture.
        self.score_text = self.font.render(str(score), True, YELLOW)
        self.score_rect = self.score_text.get_rect(midtop=(middle, 690))

        self.typed_center = (middle, int(HEIGHT * 0.69))
        self.save_button = Button(SAVE_BUTTON, (middle, 1050))


    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return "menu"
            if self.submitted:
                return "menu"
            if event.key == pygame.K_RETURN:
                return self.save()
            if event.key == pygame.K_BACKSPACE:
                self.player_name = self.player_name[:-1]
            elif len(self.player_name) < MAX_NAME_LENGTH and (event.unicode.isalnum() or event.unicode == " "):
                                                              
                self.player_name += event.unicode
        elif not self.submitted and self.save_button.is_clicked(event):
            return self.save()
        return None
        
    def save(self) -> str | None:
        name = self.player_name.strip() or DEFAULT_NAME
        self.store.add(name, self.score)
        return "menu"
    
    def draw(self, surface: pygame.Surface) -> None:
        """Draw the background, the result, the score and the name entry."""
        super().draw(surface)
        surface.blit(self.result_background, self.result_rect)
        surface.blit(self.score_text, self.score_rect)
        self.save_button.draw(surface)

        # The "_" after the name acts as a cursor.
        typed = self.input_font.render(self.player_name + "_", True, YELLOW)
        surface.blit(typed, typed.get_rect(center=self.typed_center))

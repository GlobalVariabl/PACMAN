
import pygame
from config import FPS, HEIGHT, WIDTH, HIGHSCORES_FILE


from ui.screens.instructions import InstructionsScreen
from ui.screens.screen import Screen
from ui.screens.start_menu import StartMenuScreen
from ui.screens.final_score import Final_Score
from ui.screens.scores_board import Scores_Board, HighscoreStore
from ui.screens.maze_map import Game
from ui.screens.paused import Paused


class App:
    """Opens the window, keeps the current screen, switches screens."""
    
    def __init__(self) -> None:
        """Open the window and create every screen."""
        pygame.init()
        self.window = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("PAC-MAN")
        self.clock = pygame.time.Clock()

        self.store = HighscoreStore(HIGHSCORES_FILE)
        self.newGame = Game()
        self.screens: dict[str, Screen] = {
            "menu": StartMenuScreen(),
            "instructions": InstructionsScreen(),
            "highscores": Scores_Board(self.store),
            # "game": self.newGame,
            #"paused": Paused(self.newGame)
        }
        self.current: Screen = self.screens["menu"]
        self.running = True


    def run(self) -> None:
        """Main loop: events -> update -> draw, until the user quits."""
        while self.running:
            elapsed_ms = self.clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    next_screen = self.current.handle_event(event)
                    if next_screen:
                        self.go_to(next_screen)
            
            
            self.current.update(elapsed_ms)
            
            self.current.draw(self.window)
            
            pygame.display.flip()
    
    def show_final_score(self, score: int, won: bool) -> None:
        """Build the final score screen for this game, then show it."""
        self.screens["final_score"] = Final_Score(score, won, self.store)
        self.go_to("menu")

    def go_to(self, name: str) -> None:
        """Switch to the screen called `name` ("quit" ends the program)."""
        if name == "quit":
            self.running = False
        elif 'game' == name:
            self.newGame = Game()
            self.screens["paused"] = Paused(self.newGame)
            self.current = self.newGame
        elif 'resume_game' == name:
            self.current = self.newGame
        elif name in self.screens:
            self.current = self.screens[name]
        else:
            print(f"Screen '{name}' is not built yet")
 

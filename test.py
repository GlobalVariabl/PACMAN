# test.py
"""Run the final score screen on its own:  python3 test.py"""
import sys
from pathlib import Path

import pygame

from config import WIDTH, HEIGHT          # whatever your config exports
from ui.images import AssetError
from ui.screens.final_score import Final_Score
from ui.screens.scores_board import HighscoreStore

SCORE = 9005
WIN =1      # False → GAME OVER


def main() -> int:
    pygame.init()
    try:
        pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Final Score test")

        store = HighscoreStore(Path("scores.json"))
        screen = Final_Score(SCORE, WIN, store)

        clock = pygame.time.Clock()
        running = True
        while running:
            elapsed = clock.tick(60)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    continue
                result = screen.handle_event(event)
                if result == "menu":
                    running = False
            screen.update(elapsed)
            screen.draw(pygame.display.get_surface())
            pygame.display.flip()
    except (AssetError, pygame.error, ImportError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    finally:
        pygame.quit()
    return 0


if __name__ == "__main__":
    sys.exit(main())
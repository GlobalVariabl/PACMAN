"""Settings shared by every screen: window size, colours, image files."""
from pathlib import Path

WIDTH, HEIGHT = 1900, 1300
FPS = 60

ASSETS = Path(__file__).parent / "assets"

# shared
BACKGROUND_IMAGE = ASSETS / "background-image.png"

# start menu
MENU_LOGO = ASSETS / "pac_man.png"
START_BUTTON = ASSETS / "start_game_button.png"
HIGHSCORES_BUTTON = ASSETS / "highscores_button.png"
INSTRUCTIONS_BUTTON = ASSETS / "instructions_button.png"
EXIT_BUTTON = ASSETS / "exit_button.png"

# instructions screen
INSTRUCTIONS_LOGO = ASSETS / "instructions.png"
BACK_BUTTON = ASSETS / "back_button.png"

# final score screen
DEFAULT_NAME = "DOCTOR-007"
SAVE_BUTTON = ASSETS / "save_button_ui.png"
WON = ASSETS / "won_background.png"
LOSE =  ASSETS / "lose_background.png"
MAX_NAME_LENGTH = 10

WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)
TITLE_Y = 40    
HIGHSCORES_FILE = "../Pac_man/scores.json"

# score bourd
SCORES_TEMPLATE = ASSETS / "Retro Arcade High Scores.png"
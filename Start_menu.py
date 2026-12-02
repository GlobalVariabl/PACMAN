import pygame

WIDTH, HEIGHT = 1600, 1000
BACKGROUND_IMAGE = '/home/magram/Pac_man/background-image.png'
LOGO = '/home/magram/Pac_man/pac_man.png'
START_GAME_BUTTON = '/home/magram/Pac_man/start_game_button.png'
HIGHSCORES_BUTTON = '/home/magram/Pac_man/highscores_button.png'
INSTRUCTIONS_BUTTON = '/home/magram/Pac_man/instructions_button.png'
EXIT_BUTTON = '/home/magram/Pac_man/exit_button.png'

pygame.init()

input_font = pygame.font.Font(None, 48)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("PAC-MAN")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 72)


background = pygame.image.load(BACKGROUND_IMAGE).convert()
background = pygame.transform.scale(background, (WIDTH, HEIGHT))


logo = pygame.image.load(LOGO).convert_alpha()
w, h = logo.get_size()
logo = pygame.transform.scale(logo, (int(w * 1.2), int(h * 1.2)))
logo_rect = logo.get_rect(midtop=(WIDTH // 2, 90))


# logo = pygame.image.load(LOGO).convert_alpha()
# logo_rect = logo.get_rect(midtop=(WIDTH // 2,  100))

start_button = pygame.image.load(START_GAME_BUTTON).convert_alpha()
start_button_rect = start_button.get_rect(midtop=(WIDTH // 2,  400))



highscores_button = pygame.image.load(HIGHSCORES_BUTTON).convert_alpha()
highscores_button_rect = highscores_button.get_rect(midtop=(WIDTH // 2,  500))

instructions_button = pygame.image.load(INSTRUCTIONS_BUTTON).convert_alpha()
instructions_button_rect = instructions_button.get_rect(midtop=(WIDTH // 2,  600))

exit_button = pygame.image.load(EXIT_BUTTON).convert_alpha()
exit_button_rect = exit_button.get_rect(midtop=(WIDTH // 2,  700))


runing = True
while runing:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            runing = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                runing = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            x, y = event.pos
            if (start_button_rect.left <= x <= start_button_rect.right
                    and start_button_rect.top <= y <= start_button_rect.bottom):
                runing = False
            if (highscores_button_rect.left <= x <= highscores_button_rect.right
                    and highscores_button_rect.top <= y <= highscores_button_rect.bottom):
                runing = False
            if (instructions_button_rect.left <= x <= instructions_button_rect.right
                    and instructions_button_rect.top <= y <= instructions_button_rect.bottom):
                runing = False
            if (exit_button_rect.left <= x <= exit_button_rect.right
                    and exit_button_rect.top <= y <= exit_button_rect.bottom):
                runing = False
    
    screen.blit(background, (0, 0))
    screen.blit(logo, logo_rect)
    screen.blit(start_button, start_button_rect)
    screen.blit(highscores_button, highscores_button_rect)
    screen.blit(instructions_button, instructions_button_rect)
    screen.blit(exit_button, exit_button_rect)

    pygame.display.flip()
    clock.tick(60)
    

pygame.quit()

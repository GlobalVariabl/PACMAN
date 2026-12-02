import pygame


WIDTH, HEIGHT = 1600, 1000
BACKGROUND_IMAGE = '../Pac_man/assets/background-image.png'
RED_GHOST_LOGO = '../Pac_man/assets/GO_log_Blinky.webp'
THUMB_UP_PAC_MAC = '../Pac_man/assets/THUMB_UP_PAC_MAC.png'
SAVE_BUTTON_UI =  '../Pac_man/assets/save_button_ui.png'
INPUT_NAME_berfor = '../Pac_man/assets/name_input.png'

VAR = 1627394




PLAYER_NAME = ""
MAX_LEN = 15


pygame.init()

name_submitted = False
input_font = pygame.font.Font(None, 48)


screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("GAME-ONER")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 72)

win = 0

if win:
    
    game_over_text = font.render("YOU WIN", True, (255, 255, 0))
    game_over_rect = game_over_text.get_rect(midtop=(WIDTH // 2, 40))
    logo = pygame.image.load(THUMB_UP_PAC_MAC).convert_alpha()
    w, h = logo.get_size()
    logo = pygame.transform.scale(logo, (int(w * 0.5), int(h * 0.5)))
    logo_rect = logo.get_rect(midtop=(WIDTH // 2, 30))
    
else:
    game_over_text = font.render("GAME OVER", True, (255, 0, 0))
    game_over_rect = game_over_text.get_rect(midtop=(WIDTH // 2, 40))
    logo = pygame.image.load(RED_GHOST_LOGO).convert_alpha()
    w, h = logo.get_size()
    logo = pygame.transform.scale(logo, (int(w * 0.5), int(h * 0.5)))
    logo_rect = logo.get_rect(midtop=(WIDTH // 2, game_over_rect.bottom + 30))


background = pygame.image.load(BACKGROUND_IMAGE).convert()
background = pygame.transform.scale(background, (WIDTH, HEIGHT))


# logo = pygame.image.load(LOGO).convert_alpha()
# w, h = logo.get_size()
# logo = pygame.transform.scale(logo, (int(w * 0.5), int(h * 0.5)))
# logo_rect = logo.get_rect(midtop=(WIDTH // 2, game_over_rect.bottom + 30))



final_score_text = font.render("Final Score", True, (255, 255, 255))
final_score_rect = game_over_text.get_rect(midtop=(WIDTH // 2, game_over_rect.bottom + 300))



number_score_text = font.render(f"{VAR}", True, (255, 255, 0)) # how to make it to be in sonter
number_over_rect = game_over_text.get_rect(midtop=(WIDTH // 2, game_over_rect.bottom + 450))


input_name = pygame.image.load(INPUT_NAME_berfor).convert_alpha()
w, h = input_name.get_size()
input_name = pygame.transform.scale(input_name, (int(w * 0.3), int(h * 0.3)))
input_name_rect = input_name.get_rect(midtop=(WIDTH // 2, game_over_rect.bottom + 400))


save_button = pygame.image.load(SAVE_BUTTON_UI).convert_alpha()
save_button_rect = save_button.get_rect(midtop=(WIDTH // 2, game_over_rect.bottom + 700))

runing = True
var = 1
while runing:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            runing = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                runing = False
            elif event.key == pygame.K_RETURN:
                if PLAYER_NAME.strip():              # ignore empty names
                    name_submitted = True
                    save_score(PLAYER_NAME.strip(), score) # to json
            elif event.key == pygame.K_BACKSPACE:
                PLAYER_NAME = PLAYER_NAME[:-1]
            elif len(PLAYER_NAME) < MAX_LEN and event.unicode.isprintable():
                PLAYER_NAME += event.unicode
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            x, y = event.pos
            if (save_button_rect.left <= x <= save_button_rect.right
                    and save_button_rect.top <= y <= save_button_rect.bottom):
                if PLAYER_NAME.strip():
                    name_submitted = True
                    save_score(PLAYER_NAME.strip(), VAR)


    
    screen.blit(background, (0, 0))
    screen.blit(logo, logo_rect)
    screen.blit(game_over_text, game_over_rect)
    screen.blit(final_score_text, final_score_rect)
    screen.blit(number_score_text, number_over_rect)
    screen.blit(input_name, input_name_rect)
    screen.blit(save_button, save_button_rect)

    # # Prompt + typed text (the "_" acts as a cursor)
    prompt = input_font.render(f"Enter your name: ", True, (255, 255, 255))
    typed = input_font.render(PLAYER_NAME + "_", True, (255, 255, 0))
    screen.blit(prompt, prompt.get_rect(center=(WIDTH // 2, int(HEIGHT * 0.5))))
    screen.blit(typed, typed.get_rect(center=(WIDTH // 2, int(HEIGHT * 0.6))))


    pygame.display.flip()
    clock.tick(60)
    

pygame.quit()
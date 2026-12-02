import pygame

WIDTH, HEIGHT = 1600, 1000
BACKGROUND_IMAGE = '/home/magram/Pac_man/background-image.png'
LOGO = '/home/magram/Pac_man/instructions.png'
BACK_BUTTON = '/home/magram/Pac_man/back_button.png'

pygame.init()

input_font = pygame.font.Font(None, 48)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("INSTRUCTIONS")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 72)


background = pygame.image.load(BACKGROUND_IMAGE).convert()
background = pygame.transform.scale(background, (WIDTH, HEIGHT))


logo = pygame.image.load(LOGO).convert_alpha()
w, h = logo.get_size()
logo = pygame.transform.scale(logo, (int(w * 1.2), int(h * 1.2)))
logo_rect = logo.get_rect(midtop=(WIDTH // 2, 90))



back_button = pygame.image.load(BACK_BUTTON).convert_alpha()
back_button_rect = back_button.get_rect(midtop=(WIDTH // 2,  700))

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
            if (back_button_rect.left <= x <= back_button_rect.right
                    and back_button_rect.top <= y <= back_button_rect.bottom):
                runing = False


    
    screen.blit(background, (0, 0))
    screen.blit(logo, logo_rect)
    screen.blit(back_button, back_button_rect)

    pygame.display.flip()
    clock.tick(1)
    

pygame.quit()

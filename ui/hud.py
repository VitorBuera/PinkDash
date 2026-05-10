import pygame
from core.config import WIDTH, RED, GRAY, YELLOW, CYAN, LIGHT_GRAY
from utils.assets import AssetManager

def draw_hud(surf: pygame.Surface, player: 'Player', total_coins: int) -> None:
    # Background bar
    hud_bg = pygame.Surface((WIDTH, 42), pygame.SRCALPHA)
    hud_bg.fill((0, 0, 0, 130))
    surf.blit(hud_bg, (0, 0))

    # Health (Hearts)
    for i in range(3):
        color = RED if i < player.lives else GRAY
        cx = 24 + i * 30
        pygame.draw.circle(surf, color, (cx - 6, 16), 7)
        pygame.draw.circle(surf, color, (cx + 6, 16), 7)
        pygame.draw.polygon(surf, color, [(cx - 13, 18), (cx + 13, 18), (cx, 30)])

    assets = AssetManager()
    ui_font = pygame.font.SysFont("Consolas", 20, bold=True)
    
    # Coin counter
    coin_text = ui_font.render(f"  {player.coins}/{total_coins}", True, YELLOW)
    coin_surf = assets.get_coin_surf()
    surf.blit(coin_surf, (115, 11))
    surf.blit(coin_text, (130, 11))

    # Dash status
    if player.dash_cooldown <= 0:
        dash_text = ui_font.render("DASH ready [SHIFT]", True, CYAN)
    else:
        seconds_left = player.dash_cooldown // 10 + 1
        dash_text = ui_font.render(f"DASH {seconds_left}s", True, LIGHT_GRAY)
    
    surf.blit(dash_text, (WIDTH - 210, 11))

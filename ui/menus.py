import pygame
import math
from typing import List, Optional, Tuple
from core.config import (
    WIDTH, HEIGHT, DARK_BLUE, PURPLE, LIGHT_BLUE, YELLOW, 
    WHITE, GREEN, DARK_GREEN, CYAN, GRAY, LIGHT_GRAY, RED
)
from utils.assets import AssetManager

menu_tick: int = 0

def draw_menu(surf: pygame.Surface, stars: List[Tuple[int, int, int]], bg_img: Optional[pygame.Surface] = None) -> None:
    global menu_tick
    menu_tick += 1

    if bg_img:
        surf.blit(bg_img, (0, 0))
    else:
        _draw_menu_background(surf)

    # Draw moving stars
    for (sx, sy, sr) in stars:
        px = (sx - menu_tick * 0.3) % WIDTH
        pygame.draw.circle(surf, (200, 200, 255), (int(px), sy), sr)

    # Fonts
    title_font = pygame.font.SysFont("Arial", 64, bold=True)
    medium_font = pygame.font.SysFont("Arial", 24, bold=True)
    large_font = pygame.font.SysFont("Arial", 36, bold=True)
    small_font = pygame.font.SysFont("Arial", 18)

    # Title
    title_str = "Pink Dash"
    shadow = title_font.render(title_str, True, PURPLE)
    surf.blit(shadow, shadow.get_rect(center=(WIDTH//2 + 3, 50)))

    title = title_font.render(title_str, True, LIGHT_BLUE)
    surf.blit(title, title.get_rect(center=(WIDTH//2, 47)))

    # Animated player preview
    _draw_player_preview(surf, AssetManager())

    # Play Button
    _draw_play_button(surf, large_font)

    # Controls Box
    _draw_controls_box(surf, medium_font, small_font)

    # Objective text
    obj_text = small_font.render("Collect coins, avoid enemies, and find the PORTAL!", True, CYAN)
    surf.blit(obj_text, obj_text.get_rect(center=(WIDTH//2, 512)))

def _draw_menu_background(surf: pygame.Surface) -> None:
    surf.fill(DARK_BLUE)
    for i in range(HEIGHT):
        ratio = i / HEIGHT
        r = int(10 + ratio * 20)
        g = int(10 + ratio * 15)
        b = int(30 + ratio * 30)
        pygame.draw.line(surf, (r, g, b), (0, i), (WIDTH, i))

def _draw_player_preview(surf: pygame.Surface, assets: AssetManager) -> None:
    bob = int(math.sin(menu_tick * 0.08) * 8)
    sheets = assets.get_player_sheets()
    if sheets and 'menu' in sheets:
        sheet = sheets['menu']
        max_frames = sheet.get_width() // sheet.get_height()
        frame_idx = (menu_tick // 6) % max_frames
        area = pygame.Rect(frame_idx * sheet.get_height(), 0, sheet.get_height(), sheet.get_height())
        sprite = sheet.subsurface(area)
        sprite_big = pygame.transform.scale(sprite, (120, 120))
        surf.blit(sprite_big, (WIDTH//2 - 60, 140))
    else:
        sprite_big = pygame.transform.scale(assets.get_player_surf(), (80, 100))
        surf.blit(sprite_big, (WIDTH//2 - 40, 130 + bob))

def _draw_play_button(surf: pygame.Surface, font: pygame.font.Font) -> None:
    alpha = max(0, min(255, int(120 + 75 * math.sin(menu_tick * 0.07))))
    btn_surf = pygame.Surface((340, 54), pygame.SRCALPHA)
    pygame.draw.rect(btn_surf, (*GREEN, alpha), (0, 0, 340, 54), border_radius=12)
    pygame.draw.rect(btn_surf, (*DARK_GREEN, 255), (0, 0, 340, 54), 3, border_radius=12)
    surf.blit(btn_surf, (WIDTH//2 - 170, 275))

    btn_text = font.render("▶  PLAY  [ENTER]", True, WHITE)
    surf.blit(btn_text, btn_text.get_rect(center=(WIDTH//2, 302)))

def _draw_controls_box(surf: pygame.Surface, medium_font: pygame.font.Font, small_font: pygame.font.Font) -> None:
    ctrl_bg = pygame.Surface((440, 160), pygame.SRCALPHA)
    pygame.draw.rect(ctrl_bg, (0, 0, 0, 160), (0, 0, 440, 160), border_radius=10)
    surf.blit(ctrl_bg, (WIDTH//2 - 220, 340))

    ctrl_title = medium_font.render("CONTROLS", True, YELLOW)
    surf.blit(ctrl_title, ctrl_title.get_rect(center=(WIDTH//2, 358)))

    controls = [
        ("← / A  →/ D", "Move"),
        ("W / ↑ / SPACE", "Jump"),
        ("SHIFT",         "Dash"),
        ("P",             "Pause"),
        ("TAB",           "Leaderboard"),
        ("ESC",           "Quit"),
    ]
    for idx, (key, action) in enumerate(controls):
        line = small_font.render(f"{key:<18}  =  {action}", True, WHITE)
        surf.blit(line, line.get_rect(center=(WIDTH//2, 378 + idx * 22)))

def draw_end_screen(surf: pygame.Surface, victory: bool, coins: int, total_coins: int) -> None:
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    surf.blit(overlay, (0, 0))

    title_font = pygame.font.SysFont("Arial", 64, bold=True)
    medium_font = pygame.font.SysFont("Arial", 24, bold=True)
    large_font = pygame.font.SysFont("Arial", 36, bold=True)

    if victory:
        color, msg, sub = GREEN, "🏆  YOU WIN!", f"Coins collected: {coins} / {total_coins}"
    else:
        color, msg, sub = RED, "💀  GAME OVER", "You lost all your lives..."

    t = title_font.render(msg, True, color)
    surf.blit(t, t.get_rect(center=(WIDTH//2, HEIGHT//2 - 80)))

    s = large_font.render(sub, True, WHITE)
    surf.blit(s, s.get_rect(center=(WIDTH//2, HEIGHT//2)))

    r = medium_font.render("Press ENTER to play again   |   ESC for Menu", True, LIGHT_GRAY)
    surf.blit(r, r.get_rect(center=(WIDTH//2, HEIGHT//2 + 80)))

def draw_name_input(surf: pygame.Surface, current_name: str, victory: bool, coins: int, total_coins: int) -> None:
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    surf.blit(overlay, (0, 0))

    title_font = pygame.font.SysFont("Arial", 50, bold=True)
    medium_font = pygame.font.SysFont("Arial", 24, bold=True)
    large_font = pygame.font.SysFont("Arial", 36, bold=True)

    status = "YOU WIN!" if victory else "GAME OVER"
    status_color = GREEN if victory else RED
    
    t = title_font.render(status, True, status_color)
    surf.blit(t, t.get_rect(center=(WIDTH//2, HEIGHT//2 - 120)))
    
    s = medium_font.render(f"Coins collected: {coins} / {total_coins}", True, YELLOW)
    surf.blit(s, s.get_rect(center=(WIDTH//2, HEIGHT//2 - 70)))

    if victory:
        _draw_input_box(surf, current_name, title_font, medium_font, large_font)
    else:
        r = medium_font.render("Press ESC to return to Menu", True, LIGHT_GRAY)
        surf.blit(r, r.get_rect(center=(WIDTH//2, HEIGHT//2 + 120)))

def _draw_input_box(surf: pygame.Surface, name: str, title_f: pygame.font.Font, med_f: pygame.font.Font, lrg_f: pygame.font.Font) -> None:
    prompt = lrg_f.render("ENTER YOUR NAME (Max 5 letters):", True, WHITE)
    surf.blit(prompt, prompt.get_rect(center=(WIDTH//2, HEIGHT//2 - 10)))

    box = pygame.Rect(WIDTH//2 - 100, HEIGHT//2 + 30, 200, 50)
    pygame.draw.rect(surf, GRAY, box, border_radius=8)
    pygame.draw.rect(surf, LIGHT_BLUE, box, 3, border_radius=8)

    name_txt = title_f.render(name, True, CYAN)
    surf.blit(name_txt, name_txt.get_rect(center=box.center))

    r = med_f.render("Press ENTER to save", True, LIGHT_GRAY)
    surf.blit(r, r.get_rect(center=(WIDTH//2, HEIGHT//2 + 120)))

def draw_leaderboard(surf: pygame.Surface, top_scores: List[Tuple[str, int]]) -> None:
    surf.fill(DARK_BLUE)
    
    title_font = pygame.font.SysFont("Arial", 50, bold=True)
    medium_font = pygame.font.SysFont("Arial", 28, bold=True)
    small_font = pygame.font.SysFont("Consolas", 24)

    t = title_font.render("🏆 TOP 10 PLAYERS 🏆", True, YELLOW)
    surf.blit(t, t.get_rect(center=(WIDTH//2, 60)))

    y = 130
    if not top_scores:
        empty_text = medium_font.render("No scores registered yet.", True, LIGHT_GRAY)
        surf.blit(empty_text, empty_text.get_rect(center=(WIDTH//2, y)))
    else:
        _draw_score_list(surf, top_scores, medium_font, small_font, y)

    r = medium_font.render("Press ESC to return", True, LIGHT_BLUE)
    surf.blit(r, r.get_rect(center=(WIDTH//2, HEIGHT - 50)))

def _draw_score_list(surf: pygame.Surface, scores: List[Tuple[str, int]], med_f: pygame.font.Font, sml_f: pygame.font.Font, start_y: int) -> None:
    header = med_f.render(f"{'POS':<5} {'NAME':<10} {'COINS':>8}", True, WHITE)
    surf.blit(header, header.get_rect(center=(WIDTH//2, start_y)))
    start_y += 40
    pygame.draw.line(surf, GRAY, (WIDTH//2 - 150, start_y), (WIDTH//2 + 150, start_y), 2)
    start_y += 20

    for i, (name, score) in enumerate(scores[:10]):
        color = YELLOW if i == 0 else (LIGHT_GRAY if i > 2 else WHITE)
        line = sml_f.render(f"{i+1:02d}.   {name:<10} {score:>6}", True, color)
        surf.blit(line, line.get_rect(center=(WIDTH//2, start_y)))
        start_y += 30

def draw_pause(surf: pygame.Surface) -> None:
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 150))
    surf.blit(overlay, (0, 0))

    title_font = pygame.font.SysFont("Arial", 60, bold=True)
    medium_font = pygame.font.SysFont("Arial", 24)

    t = title_font.render("PAUSED", True, YELLOW)
    surf.blit(t, t.get_rect(center=(WIDTH//2, HEIGHT//2 - 20)))

    r1 = medium_font.render("Press P to continue", True, WHITE)
    surf.blit(r1, r1.get_rect(center=(WIDTH//2, HEIGHT//2 + 40)))

    r2 = medium_font.render("Press ESC for menu", True, WHITE)
    surf.blit(r2, r2.get_rect(center=(WIDTH//2, HEIGHT//2 + 80)))


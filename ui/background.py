import pygame
import random
import math
from typing import List, Optional, Tuple
from core.config import WIDTH, HEIGHT, DARK_BLUE

STARS: List[Tuple[int, int, int]] = [
    (random.randint(0, 3000), random.randint(0, HEIGHT), random.randint(1, 3)) 
    for _ in range(120)
]

def draw_background(surf: pygame.Surface, cam_x: float, bg_img: Optional[pygame.Surface] = None) -> None:
    if bg_img:
        surf.blit(bg_img, (0, 0))
    else:
        _draw_gradient_fallback(surf)

    for (sx, sy, sr) in STARS:
        px = (sx - cam_x * 0.1) % WIDTH
        brightness = random.randint(180, 255) if sr == 1 else 220
        pygame.draw.circle(surf, (brightness, brightness, brightness), (int(px), sy), sr)

    for i in range(0, WIDTH + 100, 60):
        px = (i - cam_x * 0.3) % (WIDTH + 100)
        h = 80 + 40 * math.sin(i * 0.04)
        pygame.draw.circle(surf, (25, 30, 55), (int(px), HEIGHT - int(h)), 50)

def _draw_gradient_fallback(surf: pygame.Surface) -> None:
    for i in range(HEIGHT):
        ratio = i / HEIGHT
        r = int(15 + ratio * 10)
        g = int(20 + ratio * 15)
        b = int(40 + ratio * 30)
        pygame.draw.line(surf, (r, g, b), (0, i), (WIDTH, i))

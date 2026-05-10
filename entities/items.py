import pygame
import math
import random
from typing import Optional, Tuple
from entities.base import GameObject
from core.config import (
    RED, DARK_RED, YELLOW, ORANGE, PURPLE, LIGHT_PURPLE, GREEN
)
from utils.assets import AssetManager

class Platform(GameObject):
    def __init__(self, x: float, y: float, w: int, h: int = 18, variant: str = "normal", vel: float = 0, range_mov: float = 0):
        super().__init__(x, y, w, h)
        self.variant = variant          
        self.vel = vel
        self.range_mov = range_mov
        self.origin_x = x
        self.exact_x = float(x)
        self.direction = 1

    def update(self) -> None:
        if self.variant == "moving":
            self.exact_x += self.vel * self.direction
            self.rect.x = int(self.exact_x)
            if abs(self.exact_x - self.origin_x) > self.range_mov:
                self.direction *= -1

    def draw(self, surf: pygame.Surface, cam_x: int) -> None:
        rx = self.rect.x - cam_x
        if self.variant == "spike":
            pygame.draw.rect(surf, DARK_RED, (rx, self.rect.y, self.rect.w, self.rect.h), border_radius=3)
            for i in range(0, self.rect.w, 12):
                pygame.draw.polygon(surf, RED,
                    [(rx+i+2, self.rect.y), (rx+i+6, self.rect.y-10), (rx+i+10, self.rect.y)])
        elif self.variant == "moving":
            pygame.draw.rect(surf, (80, 160, 80),  (rx, self.rect.y, self.rect.w, self.rect.h), border_radius=5)
            pygame.draw.rect(surf, GREEN,           (rx, self.rect.y, self.rect.w, self.rect.h), 2, border_radius=5)
        else:
            pygame.draw.rect(surf, (80, 60, 40),   (rx, self.rect.y, self.rect.w, self.rect.h), border_radius=4)
            pygame.draw.rect(surf, (120, 90, 60),  (rx, self.rect.y, self.rect.w, 6), border_radius=4)
            pygame.draw.rect(surf, (60, 45, 30),   (rx, self.rect.y, self.rect.w, self.rect.h), 2, border_radius=4)

class Coin(GameObject):
    def __init__(self, x: float, y: float):
        super().__init__(x, y, 20, 20)
        self.collected = False
        
        assets = AssetManager()
        self.sheet = assets.get_coin_sheet()
        if self.sheet:
            self.anim = 0.0
            self.frame_w = 80
            self.frame_h = 80
            self.max_frames = 8
        else:
            self.anim = random.uniform(0, math.pi*2)
            self.fallback_surf = assets.get_coin_surf()

    def update(self) -> None:
        if self.sheet:
            self.anim += 0.25
        else:
            self.anim += 0.08

    def draw(self, surf: pygame.Surface, cam_x: int) -> None:
        if not self.collected:
            rx = self.rect.x - cam_x
            if self.sheet:
                idx = int(self.anim) % self.max_frames
                area = pygame.Rect(idx * self.frame_w, 0, self.frame_w, self.frame_h)
                frame_img = self.sheet.subsurface(area)
                frame_img = pygame.transform.scale(frame_img, (30, 30))
                surf.blit(frame_img, (rx - 5, self.rect.y - 5))
            else:
                bob = int(math.sin(self.anim) * 4)
                surf.blit(self.fallback_surf, (rx, self.rect.y + bob))

class Portal(GameObject):
    def __init__(self, x: float, y: float):
        super().__init__(x, y, 50, 70)
        self.anim = 0.0
        assets = AssetManager()
        self.sheet = assets.get_portal_sheet()
        self.fallback_surf = assets.get_portal_surf()

    def update(self) -> None:
        speed = 0.2 if self.sheet else 0.05
        self.anim += speed

    def draw(self, surf: pygame.Surface, cam_x: int) -> None:
        rx = self.rect.x - cam_x
        
        if self.sheet:
            frame_h = self.sheet.get_height()
            frame_w = 32 if self.sheet.get_width() == 96 else frame_h
            max_frames = self.sheet.get_width() // frame_w
            
            idx = int(self.anim) % max_frames
            area = pygame.Rect(idx * frame_w, 0, frame_w, frame_h)
            frame_img = self.sheet.subsurface(area)
            
            scale = 100 / frame_h
            new_w, new_h = int(frame_w * scale), int(frame_h * scale)
            frame_img = pygame.transform.scale(frame_img, (new_w, new_h))
            
            surf.blit(frame_img, (rx - (new_w - self.rect.w) // 2, 
                                 self.rect.y - (new_h - self.rect.h) // 2))
            
            self._draw_glow(surf, rx, 120, 0.5, 35, 25)
        else:
            scale = 1 + 0.05 * math.sin(self.anim)
            w, h = int(50 * scale), int(70 * scale)
            s = pygame.transform.scale(self.fallback_surf, (w, h))
            surf.blit(s, (rx - (w-50)//2, self.rect.y - (h-70)//2))
            self._draw_glow(surf, rx, 80, 2.0, 15, 15)

    def _draw_glow(self, surf: pygame.Surface, rx: int, size: int, freq: float, ox: int, oy: int) -> None:
        glow = pygame.Surface((size, size), pygame.SRCALPHA)
        alpha = int(30 + 15 * math.sin(self.anim * freq))
        pygame.draw.ellipse(glow, (*LIGHT_PURPLE, alpha), (0, 0, size, size))
        surf.blit(glow, (rx - ox, self.rect.y - oy))

class Particle(GameObject):
    def __init__(self, x: float, y: float, color: Tuple[int, int, int], 
                 vel_x: Optional[float] = None, vel_y: Optional[float] = None, 
                 life: Optional[int] = None, size: Optional[int] = None):
        super().__init__(x, y, 0, 0)
        self.color = color
        self.vel_x = vel_x if vel_x is not None else random.uniform(-3, 3)
        self.vel_y = vel_y if vel_y is not None else random.uniform(-5, -1)
        self.life = life if life is not None else random.randint(20, 40)
        self.max_life = self.life
        self.size = size if size is not None else random.randint(3, 7)

    def update(self) -> None:
        self.rect.x += int(self.vel_x)
        self.rect.y += int(self.vel_y)
        self.vel_y += 0.15
        self.life -= 1

    def draw(self, surf: pygame.Surface, cam_x: int = 0) -> None:
        ratio = self.life / self.max_life
        r = max(1, int(self.size * ratio))
        alpha_surf = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
        color_with_alpha = (*self.color[:3], int(255 * ratio))
        pygame.draw.circle(alpha_surf, color_with_alpha, (r, r), r)
        surf.blit(alpha_surf, (self.rect.x - cam_x - r, self.rect.y - r))

    def is_alive(self) -> bool:
        return self.life > 0


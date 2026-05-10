import pygame
import math
import random
from typing import Optional, Tuple, List
from entities.base import Entity
from utils.assets import AssetManager

class Enemy(Entity):
    def __init__(self, x: float, y: float, platform: Optional[pygame.sprite.Sprite] = None, patrol_range: Optional[Tuple[int, int]] = None):
        super().__init__(x, y, 36, 36)
        self.vel_x = random.choice([-1.5, 1.5])
        self.platform = platform
        self.patrol_range = patrol_range
        self.anim_timer = 0.0
        
        assets = AssetManager()
        self.fallback_surf = assets.get_enemy_surf()
        self.sheets = assets.get_enemy_sheets()
        self.anim_state = "enemymove"
        self.frame_idx = 0.0
        self.is_dead = False
        self.anim_ended = False
        self.exact_x = float(x)
        
        if self.platform:
            self.offset_x = float(x - self.platform.rect.x)

    def die(self) -> None:
        self.is_dead = True
        self.anim_state = "enemydie"
        self.frame_idx = 0.0
        self.vel_x = 0

    def update(self) -> None:
        if self.is_dead:
            self._update_death_animation()
            return

        self.anim_timer += 0.1
        self.frame_idx += 0.2
        
        if self.platform:
            self._patrol_platform()
        elif self.patrol_range:
            self._patrol_range()

    def _update_death_animation(self) -> None:
        self.frame_idx += 0.25
        if self.sheets and "enemydie" in self.sheets:
            sheet = self.sheets["enemydie"]
            frame_w = 81 if sheet.get_height() == 71 else sheet.get_height()
            max_frames = sheet.get_width() // frame_w
            if self.frame_idx >= max_frames - 1:
                self.anim_ended = True
        else:
            self.anim_ended = True

    def _patrol_platform(self) -> None:
        self.offset_x += self.vel_x
        limit_min = 0.0
        limit_max = float(self.platform.rect.width - self.rect.width)
        
        if self.offset_x < limit_min:
            self.offset_x = limit_min
            self.vel_x *= -1
        elif self.offset_x > limit_max:
            self.offset_x = limit_max
            self.vel_x *= -1
            
        platform_x = getattr(self.platform, 'exact_x', self.platform.rect.x)
        self.exact_x = platform_x + self.offset_x
        self.rect.x = int(self.exact_x)
        self.rect.y = self.platform.rect.y - self.rect.height

    def _patrol_range(self) -> None:
        self.exact_x += self.vel_x
        self.rect.x = int(self.exact_x)
        if self.rect.left < self.patrol_range[0] or self.rect.right > self.patrol_range[1]:
            self.vel_x *= -1

    def draw(self, surf: pygame.Surface, cam_x: int) -> None:
        rx = self.rect.x - cam_x
        if not self.is_dead:
            # Draw shadow
            shadow_surf = pygame.Surface((28, 8), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow_surf, (0, 0, 0, 80), (0, 0, 28, 8))
            surf.blit(shadow_surf, (rx + 4, self.rect.y + 32))
        
        facing_right = self.vel_x > 0
        
        if self.sheets and self.anim_state in self.sheets:
            self._draw_animated_sprite(surf, rx, facing_right)
        else:
            bob = int(math.sin(self.anim_timer) * 3)
            surf.blit(self.fallback_surf, (rx, self.rect.y + bob - 2))

    def _draw_animated_sprite(self, surf: pygame.Surface, rx: int, facing_right: bool) -> None:
        sheet = self.sheets[self.anim_state]
        frame_h = sheet.get_height()
        frame_w = 81 if frame_h == 71 else frame_h
        max_frames = sheet.get_width() // frame_w
        
        idx = int(self.frame_idx) % max_frames
        if self.is_dead and self.frame_idx >= max_frames - 1:
            idx = max_frames - 1
            
        area = pygame.Rect(idx * frame_w, 0, frame_w, frame_h)
        frame_img = sheet.subsurface(area)
        
        scale = 50 / frame_w
        new_w, new_h = int(frame_w * scale), int(frame_h * scale)
        sprite = pygame.transform.scale(frame_img, (new_w, new_h))
        sprite = pygame.transform.flip(sprite, facing_right, False)
        
        surf.blit(sprite, (rx - (new_w - self.rect.w) // 2, 
                         self.rect.y - (new_h - self.rect.h) // 2))


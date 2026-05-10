import pygame
import random
from typing import List, Optional, Dict
from entities.base import Entity
from entities.items import Particle
from core.config import (
    PLAYER_VEL_X, PLAYER_JUMP_FORCE, PLAYER_DASH_VEL, 
    PLAYER_DASH_DURATION, PLAYER_DASH_COOLDOWN,
    LIGHT_BLUE, GRAY, LIGHT_GRAY, CYAN, RED,
    EVENT_PLAYER_DAMAGE
)
from core.events import EventManager
from utils.assets import AssetManager

class Player(Entity):
    def __init__(self, x: float, y: float):
        super().__init__(x, y, 40, 50)
        self.on_ground = False
        self.lives = 3
        self.coins = 0
        self.invincible_timer = 0
        self.dash_timer = 0
        self.dash_cooldown = 0
        self.dash_direction = 1
        self.is_facing_left = False
        self.particles: List[Particle] = []
        self.current_platform = None
        
        assets = AssetManager()
        self.fallback_surf = assets.get_player_surf()
        self.sheets = assets.get_player_sheets()
        self.anim_state = "menu"
        self.frame_idx = 0.0
        self.event_manager = EventManager()
        
        self.jump_sound = assets.get_sound("jump_sound.wav")
        self.hit_sound = assets.get_sound("player_hit.mp3")

    def update_animation_state(self) -> None:
        if self.lives <= 0:
            new_state = "desappearing"
        elif self.invincible_timer > 70:
            new_state = "hit"
        elif self.dash_timer > 0:
            new_state = "dash"
        elif not self.on_ground:
            new_state = "jump" if self.vel_y < 0 else "fall"
        elif self.vel_x != 0:
            new_state = "run"
        else:
            new_state = "menu"

        if new_state != self.anim_state:
            self.anim_state = new_state
            self.frame_idx = 0.0

    def process_input(self, keys: pygame.key.ScancodeWrapper) -> None:
        self.vel_x = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vel_x = -PLAYER_VEL_X
            self.is_facing_left = True
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vel_x = PLAYER_VEL_X
            self.is_facing_left = False

        if self.dash_timer > 0:
            self.vel_x = PLAYER_DASH_VEL * self.dash_direction
            self.dash_timer -= 1

    def jump(self) -> None:
        if self.on_ground:
            self.vel_y = PLAYER_JUMP_FORCE
            self.on_ground = False
            self._spawn_jump_particles()
            if self.jump_sound:
                self.jump_sound.play()

    def dash(self) -> None:
        if self.dash_cooldown <= 0 and self.dash_timer <= 0:
            self.dash_direction = -1 if self.is_facing_left else 1
            self.dash_timer = PLAYER_DASH_DURATION
            self.dash_cooldown = PLAYER_DASH_COOLDOWN
            for _ in range(10):
                self.particles.append(Particle(
                    self.rect.centerx, self.rect.centery,
                    LIGHT_BLUE,
                    vel_x=random.uniform(-2, 2) - self.dash_direction * 3,
                    vel_y=random.uniform(-2, 2)
                ))

    def _spawn_jump_particles(self) -> None:
        for _ in range(6):
            self.particles.append(Particle(
                self.rect.centerx, self.rect.bottom,
                LIGHT_GRAY, vel_y=random.uniform(0, 2)
            ))

    def apply_physics(self, platforms: List[pygame.sprite.Sprite]) -> None:
        self.apply_gravity()

        if self.on_ground and self.current_platform and getattr(self.current_platform, 'variant', None) == "moving":
            self.rect.x += int(self.current_platform.vel * self.current_platform.direction)

        self.rect.x += int(self.vel_x)
        self._handle_collision_x(platforms)

        self.on_ground = False
        self.rect.y += int(self.vel_y)
        self._handle_collision_y(platforms)
        
        # Ground check
        self.current_platform = None
        self.rect.y += 1
        for p in platforms:
            if p.variant != "spike" and self.rect.colliderect(p.rect):
                if self.vel_y >= 0:
                    self.on_ground = True
                    self.current_platform = p
                break
        self.rect.y -= 1

        if self.dash_cooldown > 0:
            self.dash_cooldown -= 1

        if self.invincible_timer > 0:
            self.invincible_timer -= 1
        
        self.update_animation_state()
        self._update_animation_frame()

        if self.dash_timer > 0:
            self.particles.append(Particle(
                self.rect.centerx, self.rect.centery,
                CYAN, vel_x=0, vel_y=0, life=8, size=5
            ))

        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.is_alive()]

    def _update_animation_frame(self) -> None:
        speed = 0.4 if self.anim_state == "run" else 0.2
        self.frame_idx += speed

    def _handle_collision_x(self, platforms: List[pygame.sprite.Sprite]) -> None:
        for p in platforms:
            if p.variant == "spike": continue
            if self.rect.colliderect(p.rect):
                if self.vel_x > 0:
                    self.rect.right = p.rect.left
                elif self.vel_x < 0:
                    self.rect.left = p.rect.right
                self.vel_x = 0

    def _handle_collision_y(self, platforms: List[pygame.sprite.Sprite]) -> None:
        for p in platforms:
            if self.rect.colliderect(p.rect):
                if p.variant == "spike":
                    self.take_damage()
                    return
                if self.vel_y > 0:
                    self.rect.bottom = p.rect.top
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.rect.top = p.rect.bottom
                    self.vel_y = 0

    def take_damage(self) -> None:
        if self.invincible_timer > 0 or self.lives <= 0:
            return
        self.lives -= 1
        self.invincible_timer = 90
        self.vel_y = -8
        if self.hit_sound:
            self.hit_sound.play()
        self.event_manager.emit(EVENT_PLAYER_DAMAGE)
        for _ in range(15):
            self.particles.append(Particle(
                self.rect.centerx, self.rect.centery, RED
            ))

    def draw(self, surf: pygame.Surface, cam_x: int) -> None:
        for p in self.particles:
            p.draw(surf, cam_x)

        rx = self.rect.x - cam_x
        
        # Flashing effect when invincible
        should_draw = True
        if self.invincible_timer > 0 and (self.invincible_timer // 5) % 2 == 0:
            if self.lives > 0 and self.anim_state != "hit":
                should_draw = False

        if should_draw:
            self._draw_player_sprite(surf, rx)

        if self.dash_cooldown > 0:
            self._draw_dash_bar(surf, rx)

    def _draw_player_sprite(self, surf: pygame.Surface, rx: int) -> None:
        if self.sheets and self.anim_state in self.sheets:
            sheet = self.sheets[self.anim_state]
            frame_h = sheet.get_height()
            frame_w = frame_h
            max_frames = sheet.get_width() // frame_w
            
            if self.anim_state == "desappearing" and self.frame_idx >= max_frames - 1:
                self.frame_idx = float(max_frames - 1)
            
            idx = int(self.frame_idx) % max_frames
            area = pygame.Rect(idx * frame_w, 0, frame_w, frame_h)
            frame_img = sheet.subsurface(area)
            
            scale = 60 / 32
            sprite = pygame.transform.scale(frame_img, (int(frame_w * scale), int(frame_h * scale)))
            sprite = pygame.transform.flip(sprite, self.is_facing_left, False)
            
            surf.blit(sprite, (rx - (sprite.get_width() - self.rect.w) // 2, 
                             self.rect.y - (sprite.get_height() - self.rect.h) // 2))
        else:
            sprite = pygame.transform.flip(self.fallback_surf, self.is_facing_left, False)
            surf.blit(sprite, (rx, self.rect.y))

    def _draw_dash_bar(self, surf: pygame.Surface, rx: int) -> None:
        ratio = 1 - self.dash_cooldown / PLAYER_DASH_COOLDOWN
        pygame.draw.rect(surf, GRAY, (rx, self.rect.bottom + 4, 40, 5), border_radius=2)
        pygame.draw.rect(surf, CYAN, (rx, self.rect.bottom + 4, int(40 * ratio), 5), border_radius=2)


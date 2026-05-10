import pygame
import sys
import random
import os
from typing import List, Optional, Tuple

from core.config import (
    WIDTH, HEIGHT, FPS, TITLE, 
    MUSIC_VOLUME, CAMERA_SMOOTHING
)
from core.database import ScoreRepository
from game.level import generate_level
from entities.player import Player
from ui.background import draw_background
from ui.hud import draw_hud
from ui.menus import (
    draw_menu, draw_end_screen, draw_name_input, 
    draw_leaderboard, draw_pause
)
from utils.assets import AssetManager

# Game States
STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_GAMEOVER = "gameover"
STATE_LEADERBOARD = "leaderboard"
STATE_PAUSE = "pause"
STATE_INPUT_NAME = "input_name"

class GameEngine:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        
        self.state = STATE_MENU
        self.assets = AssetManager()
        self.repository = ScoreRepository()
        
        self.player_name = ""
        self.victory = False
        self.camera_x = 0.0
        
        # Load background music
        self.music_loaded = False
        try:
            music_path = os.path.join("assets", "Background_sound.mp3")
            if os.path.exists(music_path):
                pygame.mixer.music.load(music_path)
                pygame.mixer.music.set_volume(MUSIC_VOLUME)
                self.music_loaded = True
        except pygame.error:
            pass

        self.coin_sound = self.assets.get_sound("coin_sound.mp3")
        self.enemy_hit_sound = self.assets.get_sound("hit_enemy.mp3")
        self.level_complete_sound = self.assets.get_sound("game_start.mp3")
        
        # Initial Menu Stars
        self.menu_stars = [
            (random.randint(0, WIDTH * 3), random.randint(0, HEIGHT), random.randint(1, 3)) 
            for _ in range(80)
        ]
        
        self.reset_game()

    def reset_game(self) -> None:
        self.platforms, self.enemies, self.coins, self.portal = generate_level()
        self.player = Player(100, 450)
        self.camera_x = 0.0
        self.total_coins = len(self.coins)
        self.victory = False

    def run(self) -> None:
        while True:
            self._handle_events()
            self._update()
            self._draw()
            self.clock.tick(FPS)

    def _handle_events(self) -> None:
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                self._handle_keydown(event)
            
            if self.state == STATE_INPUT_NAME and event.type == pygame.KEYDOWN:
                self._handle_name_input(event)

    def _handle_keydown(self, event: pygame.event.Event) -> None:
        if self.state == STATE_MENU:
            if event.key == pygame.K_RETURN:
                self.reset_game()
                self.state = STATE_PLAYING
                if self.music_loaded:
                    pygame.mixer.music.play(-1)
            elif event.key == pygame.K_TAB:
                self.state = STATE_LEADERBOARD
            elif event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()

        elif self.state == STATE_PLAYING:
            if event.key in (pygame.K_w, pygame.K_UP, pygame.K_SPACE):
                self.player.jump()
            elif event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                self.player.dash()
            elif event.key == pygame.K_p:
                self.state = STATE_PAUSE
                if self.music_loaded:
                    pygame.mixer.music.pause()

        elif self.state == STATE_PAUSE:
            if event.key == pygame.K_p:
                self.state = STATE_PLAYING
                if self.music_loaded:
                    pygame.mixer.music.unpause()
            elif event.key == pygame.K_ESCAPE:
                self.state = STATE_MENU
                if self.music_loaded:
                    pygame.mixer.music.stop()

        elif self.state in (STATE_GAMEOVER, STATE_LEADERBOARD):
            if event.key == pygame.K_ESCAPE:
                self.state = STATE_MENU

    def _handle_name_input(self, event: pygame.event.Event) -> None:
        if event.key == pygame.K_RETURN and self.player_name:
            self.repository.save_score(self.player_name, self.player.coins)
            self.player_name = ""
            self.state = STATE_MENU
        elif event.key == pygame.K_BACKSPACE:
            self.player_name = self.player_name[:-1]
        elif event.key == pygame.K_ESCAPE:
            self.state = STATE_MENU
        elif len(self.player_name) < 5 and event.unicode.isalnum():
            self.player_name += event.unicode.upper()

    def _update(self) -> None:
        if self.state == STATE_PLAYING:
            keys = pygame.key.get_pressed()
            self.player.process_input(keys)
            self.player.apply_physics(self.platforms)
            
            self._update_camera()
            self._check_collisions()
            self._check_game_status()

    def _update_camera(self) -> None:
        target_cam_x = self.player.rect.centerx - WIDTH // 2
        self.camera_x += (target_cam_x - self.camera_x) * CAMERA_SMOOTHING
        self.camera_x = max(0, self.camera_x)

    def _check_collisions(self) -> None:
        # Update interactive items
        for p in self.platforms: p.update()
        for c in self.coins: c.update()
        self.portal.update()

        # Coin collection
        for coin in self.coins:
            if not coin.collected and self.player.rect.colliderect(coin.rect):
                coin.collected = True
                self.player.coins += 1
                if self.coin_sound: self.coin_sound.play()

        # Enemy interactions
        for enemy in self.enemies:
            if enemy.is_dead:
                if enemy.anim_ended: self.enemies.remove(enemy)
                else: enemy.update()
                continue
            
            enemy.update()
            if self.player.rect.colliderect(enemy.rect):
                if self.player.vel_y > 0 and self.player.rect.bottom < enemy.rect.centery + 10:
                    enemy.die()
                    self.player.vel_y = -10
                    if self.enemy_hit_sound: self.enemy_hit_sound.play()
                else:
                    self.player.take_damage()

    def _check_game_status(self) -> None:
        # Fall out of bounds
        if self.player.rect.top > HEIGHT + 100:
            self.player.lives = 0

        # Game Over condition
        if self.player.lives <= 0:
            if self.player.anim_state == "desappearing" and self.player.frame_idx >= 6:
                self.state = STATE_INPUT_NAME
                self.victory = False
                if self.music_loaded:
                    pygame.mixer.music.fadeout(1000)

        # Victory condition
        if self.player.rect.colliderect(self.portal.rect):
            self.victory = True
            self.state = STATE_INPUT_NAME
            if self.level_complete_sound: self.level_complete_sound.play()
            if self.music_loaded:
                pygame.mixer.music.fadeout(1000)

    def _draw(self) -> None:
        if self.state == STATE_MENU:
            bg_imgs = self.assets.get_background_images()
            draw_menu(self.screen, self.menu_stars, bg_imgs[0] if bg_imgs else None)
        
        elif self.state in (STATE_PLAYING, STATE_PAUSE, STATE_INPUT_NAME):
            bg_imgs = self.assets.get_background_images()
            draw_background(self.screen, self.camera_x, bg_imgs[0] if bg_imgs else None)
            
            for p in self.platforms: p.draw(self.screen, int(self.camera_x))
            for c in self.coins: c.draw(self.screen, int(self.camera_x))
            self.portal.draw(self.screen, int(self.camera_x))
            for e in self.enemies: e.draw(self.screen, int(self.camera_x))
            
            self.player.draw(self.screen, int(self.camera_x))
            draw_hud(self.screen, self.player, self.total_coins)
            
            if self.state == STATE_PAUSE:
                draw_pause(self.screen)
            elif self.state == STATE_INPUT_NAME:
                draw_name_input(self.screen, self.player_name, self.victory, self.player.coins, self.total_coins)

        elif self.state == STATE_LEADERBOARD:
            draw_leaderboard(self.screen, self.repository.get_top_scores())

        pygame.display.flip()

if __name__ == "__main__":
    game = GameEngine()
    game.run()

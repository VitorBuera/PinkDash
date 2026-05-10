import pygame
import math
import os
from typing import Dict, List, Optional, Tuple
from core.config import (
    WIDTH, HEIGHT, BLUE, LIGHT_BLUE, BLACK, WHITE, 
    RED, DARK_RED, YELLOW, ORANGE, PURPLE, LIGHT_PURPLE,
    SFX_VOLUME
)

class AssetManager:
    _instance: Optional['AssetManager'] = None

    def __new__(cls) -> 'AssetManager':
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_fonts()
            cls._instance._sounds: Dict[str, pygame.mixer.Sound] = {}
        return cls._instance

    def _init_fonts(self) -> None:
        pygame.font.init()
        self.small_font = pygame.font.SysFont("Arial", 18)

    def get_player_surf(self, w: int = 40, h: int = 50) -> pygame.Surface:
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(surf, LIGHT_BLUE,  (8, 18, 24, 26), border_radius=4)
        pygame.draw.circle(surf, (220, 180, 140), (w//2, 13), 12)
        pygame.draw.circle(surf, BLACK, (w//2 - 4, 11), 3)
        pygame.draw.circle(surf, BLACK, (w//2 + 4, 11), 3)
        pygame.draw.circle(surf, WHITE, (w//2 - 3, 10), 1)
        pygame.draw.circle(surf, WHITE, (w//2 + 5, 10), 1)
        pygame.draw.rect(surf, BLUE, (10, 42, 8, 8), border_radius=2)
        pygame.draw.rect(surf, BLUE, (22, 42, 8, 8), border_radius=2)
        pygame.draw.rect(surf, LIGHT_BLUE, (0, 20, 8, 16), border_radius=3)
        pygame.draw.rect(surf, LIGHT_BLUE, (32, 20, 8, 16), border_radius=3)
        return surf

    def get_player_sheets(self) -> Dict[str, pygame.Surface]:
        if not hasattr(self, '_player_sheets'):
            self._player_sheets: Dict[str, pygame.Surface] = {}
            names = ['Run', 'Fall', 'Hit', 'Jump', 'Dash', 'Desappearing', 'Menu']
            for name in names:
                try:
                    img = pygame.image.load(f"assets/{name}.png").convert_alpha()
                    self._player_sheets[name.lower()] = img
                except (FileNotFoundError, pygame.error):
                    pass
        return self._player_sheets

    def get_enemy_sheets(self) -> Dict[str, pygame.Surface]:
        if not hasattr(self, '_enemy_sheets'):
            self._enemy_sheets: Dict[str, pygame.Surface] = {}
            for name in ['EnemyMove', 'EnemyDie']:
                try:
                    img = pygame.image.load(f"assets/{name}.png").convert_alpha()
                    self._enemy_sheets[name.lower()] = img
                except (FileNotFoundError, pygame.error):
                    pass
        return self._enemy_sheets

    def get_enemy_surf(self, w: int = 36, h: int = 36) -> pygame.Surface:
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.circle(surf, DARK_RED, (w//2, h//2), 17)
        pygame.draw.circle(surf, RED,     (w//2, h//2), 13)
        pygame.draw.circle(surf, YELLOW, (w//2 - 5, h//2 - 3), 5)
        pygame.draw.circle(surf, YELLOW, (w//2 + 5, h//2 - 3), 5)
        pygame.draw.circle(surf, BLACK,   (w//2 - 4, h//2 - 3), 3)
        pygame.draw.circle(surf, BLACK,   (w//2 + 6, h//2 - 3), 3)
        pygame.draw.arc(surf, BLACK, (w//2 - 6, h//2 + 2, 12, 8), math.pi, 2*math.pi, 2)
        pygame.draw.polygon(surf, ORANGE, [(w//2-10, 5), (w//2-6, -3), (w//2-2, 5)])
        pygame.draw.polygon(surf, ORANGE, [(w//2+2,  5), (w//2+6, -3), (w//2+10,5)])
        return surf

    def get_coin_sheet(self) -> Optional[pygame.Surface]:
        if not hasattr(self, '_coin_sheet'):
            try:
                self._coin_sheet = pygame.image.load("assets/coin.png").convert_alpha()
            except (FileNotFoundError, pygame.error):
                self._coin_sheet = None
        return self._coin_sheet

    def get_coin_surf(self, r: int = 10) -> pygame.Surface:
        surf = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
        pygame.draw.circle(surf, YELLOW, (r, r), r)
        pygame.draw.circle(surf, ORANGE, (r, r), r, 2)
        surf_t = self.small_font.render("$", True, ORANGE)
        surf.blit(surf_t, surf_t.get_rect(center=(r, r)))
        return surf

    def get_portal_sheet(self) -> Optional[pygame.Surface]:
        if not hasattr(self, '_portal_sheet'):
            try:
                for ext in ["gif", "png"]:
                    path = f"assets/Portal.{ext}"
                    if os.path.exists(path):
                        self._portal_sheet = pygame.image.load(path).convert_alpha()
                        break
                else:
                    self._portal_sheet = None
            except Exception:
                self._portal_sheet = None
        return self._portal_sheet

    def get_portal_surf(self, w: int = 50, h: int = 70) -> pygame.Surface:
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        for i in range(5, 0, -1):
            alpha = 60 + i * 30
            c = (*LIGHT_PURPLE, alpha)
            s = pygame.Surface((w, h), pygame.SRCALPHA)
            pygame.draw.ellipse(s, c, (w//2 - i*5, h//2 - i*7, i*10, i*14))
            surf.blit(s, (0, 0))
        pygame.draw.ellipse(surf, PURPLE,       (w//2-20, h//2-28, 40, 56), 3)
        pygame.draw.ellipse(surf, LIGHT_PURPLE, (w//2-12, h//2-18, 24, 36))
        return surf

    def get_background_images(self) -> List[pygame.Surface]:
        if not hasattr(self, '_bg_images'):
            self._bg_images: List[pygame.Surface] = []
            assets_dir = "assets"
            if os.path.exists(assets_dir):
                for file in os.listdir(assets_dir):
                    if file.startswith("Purple_Nebula_Bg_") and file.endswith(".png"):
                        try:
                            img = pygame.image.load(os.path.join(assets_dir, file)).convert()
                            img = pygame.transform.scale(img, (WIDTH, HEIGHT))
                            self._bg_images.append(img)
                        except pygame.error:
                            pass
        return self._bg_images

    def get_sound(self, name: str) -> Optional[pygame.mixer.Sound]:
        if name not in self._sounds:
            try:
                path = f"assets/{name}"
                sound = pygame.mixer.Sound(path)
                sound.set_volume(SFX_VOLUME)
                self._sounds[name] = sound
            except (FileNotFoundError, pygame.error):
                self._sounds[name] = None
        return self._sounds[name]


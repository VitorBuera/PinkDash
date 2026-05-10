import pygame
from core.config import GRAVITY, MAX_FALL

class GameObject:
    def __init__(self, x: float, y: float, width: int, height: int):
        self.rect = pygame.Rect(int(x), int(y), width, height)

    def update(self) -> None:
        pass

    def draw(self, surface: pygame.Surface, cam_x: int) -> None:
        pass

class Entity(GameObject):
    def __init__(self, x: float, y: float, width: int, height: int):
        super().__init__(x, y, width, height)
        self.vel_x: float = 0.0
        self.vel_y: float = 0.0
        self.alive: bool = True

    def apply_gravity(self) -> None:
        self.vel_y = min(self.vel_y + GRAVITY, MAX_FALL)


import pygame
from typing import Tuple

# Screen Settings
WIDTH = 900
HEIGHT = 550
FPS = 60
TITLE = "Pink Dash"

# Color Palette
BLACK: Tuple[int, int, int]        = (0,   0,   0)
WHITE: Tuple[int, int, int]       = (255, 255, 255)
GRAY: Tuple[int, int, int]         = (60,  60,  60)
LIGHT_GRAY: Tuple[int, int, int]   = (120, 120, 120)
DARK_BLUE: Tuple[int, int, int]    = (15,  20,  40)
BLUE: Tuple[int, int, int]          = (50,  100, 200)
LIGHT_BLUE: Tuple[int, int, int]    = (100, 160, 255)
GREEN: Tuple[int, int, int]         = (60,  200, 80)
DARK_GREEN: Tuple[int, int, int]    = (30,  120, 50)
RED: Tuple[int, int, int]           = (220, 50,  50)
DARK_RED: Tuple[int, int, int]      = (140, 20,  20)
YELLOW: Tuple[int, int, int]        = (255, 220, 50)
ORANGE: Tuple[int, int, int]        = (255, 140, 0)
PURPLE: Tuple[int, int, int]        = (130, 50,  200)
LIGHT_PURPLE: Tuple[int, int, int]  = (180, 100, 255)
CYAN: Tuple[int, int, int]          = (50,  220, 220)

# System Events
EVENT_PLAYER_DAMAGE = "player_damage"
EVENT_PLAYER_DEATH = "player_death"
EVENT_LEVEL_COMPLETE = "level_complete"

# Audio Settings
MUSIC_VOLUME = 0.05
SFX_VOLUME = 0.25

# Physics Constants
GRAVITY = 0.55
MAX_FALL = 18
PLAYER_VEL_X = 4.5
PLAYER_JUMP_FORCE = -13
PLAYER_DASH_VEL = 11
PLAYER_DASH_DURATION = 12
PLAYER_DASH_COOLDOWN = 45
CAMERA_SMOOTHING = 0.1

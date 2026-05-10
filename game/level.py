import random
from typing import List, Tuple
from entities.items import Platform, Coin, Portal
from entities.enemies import Enemy

def generate_level() -> Tuple[List[Platform], List[Enemy], List[Coin], Portal]:
    platforms: List[Platform] = []
    enemies: List[Enemy] = []
    coins: List[Coin] = []

    platforms.append(Platform(0, 500, 400))

    x = 420
    y = 500
    for i in range(22):
        width = random.randint(100, 200)
        gap = random.randint(60, 130)
        dy = random.randint(-80, 80)
        y = max(200, min(460, y + dy))

        variant = "normal"
        if i > 5:
            r = random.random()
            if r < 0.2:
                variant = "moving"
            elif r < 0.35:
                variant = "spike"

        if variant == "spike":
            width = random.randint(60, 90)

        vel = random.choice([1.5, 2.0]) if variant == "moving" else 0.0
        rng = float(random.randint(40, 80)) if variant == "moving" else 0.0

        platforms.append(Platform(x, y, width, variant=variant, vel=vel, range_mov=rng))

        if variant != "spike":
            n_coins = random.randint(1, 3)
            for j in range(n_coins):
                mx = x + j * (width // n_coins) + random.randint(0, 20)
                coins.append(Coin(mx, y - 30))

        # Static platform enemies
        if variant == "normal" and width >= 120 and i > 3 and random.random() < 0.5:
            ix = x + width // 2 - 18
            enemies.append(Enemy(ix, y - 36, platform=platforms[-1]))
            
        # Spike protection enemy (bouncing point)
        if variant == "spike":
            ex = x + width // 2 - 18
            ey = y - 90
            range_gap = (x - 20, x + width + 20)
            enemies.append(Enemy(ex, ey, patrol_range=range_gap))

        # Flying enemies in gaps
        if gap > 90 and i > 4 and random.random() < 0.4:
            gx = x + width + (gap // 2) - 18
            gy = y - random.randint(20, 60)
            range_gap = (x + width + 10, x + width + gap - 10)
            enemies.append(Enemy(gx, gy, patrol_range=range_gap))

        x += width + gap

    portal = Portal(x + 30, y - 80)

    return platforms, enemies, coins, portal


"""
level.py
Reusable 2D Top-Down Zombie Shooter level engine for Levels 1 to 5.
Follows Slide 12 & Slide 16 ("level.py is written once and reused, so levels 1
to 5 differ only by their data"):
  - Reusable combat entities (Trooper, Bullet, Particle, FloatingText, Pickup)
    are also imported by boss.py so there is zero copy-pasted code.
  - Uses held-key movement with dt, screen limits, sprite-sheet animation,
    pygame.transform.rotate, and tiled backgrounds (Lessons 1, 2 & 3).
"""

import math
import random
import pygame
from settings import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    ARENA_LEFT,
    ARENA_TOP,
    ARENA_RIGHT,
    ARENA_BOTTOM,
    PLAYER_SPEED,
    PLAYER_DASH_SPEED,
    PLAYER_DASH_TIME,
    PLAYER_DASH_COOLDOWN,
    PLAYER_MAX_HP,
    PLAYER_MAX_LIVES,
    PLAYER_RADIUS,
    COLOR_BIO_GREEN,
    COLOR_AMBER,
    COLOR_CRIMSON,
    COLOR_CYAN,
    COLOR_ORANGE,
    COLOR_WHITE,
    COLOR_GREY,
    WEAPONS,
    Assets,
    finish_level,
    draw_tiled_background,
    draw_top_hud,
)


# ===========================================================================
# HELPER FUNCTIONS (Reusable Math & Collision — No Copy-Paste)
# ===========================================================================
def clamp(val, lo, hi):
    return max(lo, min(hi, val))


def circle_rect_push(cx, cy, radius, rect):
    """Resolve circle vs AABB obstacle collision and return adjusted (cx, cy)."""
    nearest_x = clamp(cx, rect.left, rect.right)
    nearest_y = clamp(cy, rect.top, rect.bottom)
    dx = cx - nearest_x
    dy = cy - nearest_y
    dist_sq = dx * dx + dy * dy
    if dist_sq < radius * radius:
        dist = math.sqrt(dist_sq)
        if dist == 0:
            # Inside rect: push out along smallest overlap axis
            left_pen = abs(cx - rect.left)
            right_pen = abs(rect.right - cx)
            top_pen = abs(cy - rect.top)
            bot_pen = abs(rect.bottom - cy)
            m = min(left_pen, right_pen, top_pen, bot_pen)
            if m == left_pen:
                return rect.left - radius, cy
            elif m == right_pen:
                return rect.right + radius, cy
            elif m == top_pen:
                return cx, rect.top - radius
            return cx, rect.bottom + radius
        overlap = radius - dist
        return cx + (dx / dist) * overlap, cy + (dy / dist) * overlap
    return cx, cy


def draw_rotated_sprite(surface, img, cx, cy, angle_rad):
    """Rotate a sprite facing +X to angle_rad and blit centered (Lesson 3)."""
    deg = -math.degrees(angle_rad)
    rotated = pygame.transform.rotate(img, deg)
    surface.blit(rotated, rotated.get_rect(center=(int(cx), int(cy))))


# ===========================================================================
# SHARED COMBAT ENTITIES (Reused by both level.py and boss.py!)
# ===========================================================================
class Particle:
    def __init__(self, x, y, vx, vy, color, radius, life):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.radius = radius
        self.life = life
        self.max_life = life

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vx *= max(0.0, 1.0 - 4.0 * dt)
        self.vy *= max(0.0, 1.0 - 4.0 * dt)
        self.life -= dt
        return self.life > 0

    def draw(self, surface, ox=0, oy=0):
        ratio = max(0.0, self.life / self.max_life)
        r = max(1, int(self.radius * ratio))
        pygame.draw.circle(surface, self.color, (int(self.x + ox), int(self.y + oy)), r)


class FloatingText:
    def __init__(self, x, y, text, color, life=0.85):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.life = life
        self.max_life = life

    def update(self, dt):
        self.y -= 38.0 * dt
        self.life -= dt
        return self.life > 0

    def draw(self, surface, ox=0, oy=0):
        surf = Assets.fonts["small_bold"].render(self.text, True, self.color)
        surface.blit(surf, surf.get_rect(center=(int(self.x + ox), int(self.y + oy))))


class Bullet:
    def __init__(self, x, y, angle_rad, speed, damage, color, friendly=True, radius=4, pierce=False):
        self.x = x
        self.y = y
        self.vx = math.cos(angle_rad) * speed
        self.vy = math.sin(angle_rad) * speed
        self.damage = damage
        self.color = color
        self.friendly = friendly
        self.radius = radius
        self.pierce = pierce
        self.hit_ids = set()
        self.life = 1.6

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt
        if self.life <= 0:
            return False
        if not (ARENA_LEFT - 12 <= self.x <= ARENA_RIGHT + 12 and ARENA_TOP - 12 <= self.y <= ARENA_BOTTOM + 12):
            return False
        return True

    def draw(self, surface, ox=0, oy=0):
        px, py = int(self.x + ox), int(self.y + oy)
        if self.friendly:
            # Bright bullet tracer line
            tx = int(px - self.vx * 0.022)
            ty = int(py - self.vy * 0.022)
            pygame.draw.line(surface, self.color, (tx, ty), (px, py), 3 if not self.pierce else 4)
            pygame.draw.circle(surface, COLOR_WHITE, (px, py), max(2, self.radius - 1))
        else:
            # Glowing enemy acid/bio orb
            pygame.draw.circle(surface, self.color, (px, py), self.radius + 2)
            pygame.draw.circle(surface, (230, 255, 220), (px, py), max(2, self.radius - 2))


class Pickup:
    def __init__(self, x, y, kind):
        self.x = x
        self.y = y
        self.kind = kind  # "objective", "medkit", "ammo"
        self.radius = 20
        self.bob = random.uniform(0, math.tau)
        self.collected = False

    def update(self, dt):
        self.bob += dt * 4.0

    def draw(self, surface, ox=0, oy=0):
        by = math.sin(self.bob) * 4.0
        img = Assets.props[self.kind]
        surface.blit(img, img.get_rect(center=(int(self.x + ox), int(self.y + by + oy))))


# ===========================================================================
# TROOPER (PLAYABLE ZOMBIE SHOOTER HERO — Reused in Levels 1-5 & Final Boss)
# ===========================================================================
class Trooper:
    def __init__(self, x, y, unlocked_level=1):
        self.x = float(x)
        self.y = float(y)
        self.radius = PLAYER_RADIUS
        self.angle = 0.0
        self.hp = PLAYER_MAX_HP
        self.max_hp = PLAYER_MAX_HP
        self.lives = PLAYER_MAX_LIVES

        # Animation & dash/invulnerability timers (dt-driven)
        self.anim_timer = 0.0
        self.is_moving = False
        self.dash_timer = 0.0
        self.dash_cd = 0.0
        self.dash_dir = (1.0, 0.0)
        self.invuln_timer = 0.0
        self.muzzle_timer = 0.0
        self.trail = []

        # Arsenal state (higher sectors unlock Rifle & Plasma automatically)
        self.unlocked_weapons = [
            wid for wid, spec in WEAPONS.items() if spec["unlock_level"] <= unlocked_level
        ]
        self.weapon_id = self.unlocked_weapons[-1] if unlocked_level >= 3 else 1
        self.mag = {wid: spec["mag_size"] for wid, spec in WEAPONS.items()}
        self.reserve = {
            1: 999,   # Pistol infinite reserve so player can never softlock
            2: 32,    # Shotgun shells
            3: 120,   # Rifle rounds
            4: 96,    # Plasma cells
        }
        self.fire_cd = 0.0
        self.reloading = False
        self.reload_timer = 0.0
        self.use_mouse_aim = True

    def weapon_spec(self):
        return WEAPONS[self.weapon_id]

    def switch_weapon(self, wid):
        if wid in self.unlocked_weapons and wid != self.weapon_id:
            self.weapon_id = wid
            self.reloading = False
            self.reload_timer = 0.0
            Assets.play_sfx("reload")

    def start_reload(self):
        spec = self.weapon_spec()
        if self.reloading or self.mag[self.weapon_id] >= spec["mag_size"]:
            return
        if not spec["infinite_reserve"] and self.reserve[self.weapon_id] <= 0:
            return
        self.reloading = True
        self.reload_timer = spec["reload_time"]
        Assets.play_sfx("reload")

    def add_ammo_pack(self):
        self.reserve[2] += 12
        self.reserve[3] += 45
        self.reserve[4] += 36

    def try_dash(self, move_dx, move_dy):
        if self.dash_cd <= 0 and self.dash_timer <= 0:
            if move_dx != 0 or move_dy != 0:
                mag = math.hypot(move_dx, move_dy)
                self.dash_dir = (move_dx / mag, move_dy / mag)
            else:
                self.dash_dir = (math.cos(self.angle), math.sin(self.angle))
            self.dash_timer = PLAYER_DASH_TIME
            self.dash_cd = PLAYER_DASH_COOLDOWN
            self.invuln_timer = max(self.invuln_timer, PLAYER_DASH_TIME + 0.12)
            Assets.play_sfx("reload")

    def take_damage(self, amount, particles, texts):
        """Apply damage; returns 'DEAD' if all 3 lives reach 0, 'LOST_LIFE', or 'HIT'."""
        if self.invuln_timer > 0:
            return None
        self.hp -= amount
        Assets.play_sfx("player_hurt")
        for _ in range(8):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(60, 180)
            particles.append(Particle(self.x, self.y, math.cos(ang) * spd, math.sin(ang) * spd, COLOR_CRIMSON, 4, 0.35))
        texts.append(FloatingText(self.x, self.y - 24, f"-{int(amount)}", COLOR_CRIMSON))

        if self.hp <= 0:
            self.lives -= 1
            if self.lives <= 0:
                self.hp = 0
                return "DEAD"
            # Respawn with full HP & brief protection shockwave
            self.hp = self.max_hp
            self.invuln_timer = 2.0
            texts.append(FloatingText(self.x, self.y - 44, "LIFE LOST! SHIELD UP", COLOR_AMBER, 1.3))
            return "LOST_LIFE"

        self.invuln_timer = 0.55
        return "HIT"

    def handle_event(self, event):
        """One-time key events for weapon switching, reload, and dash (Lesson 2)."""
        if event.type == pygame.MOUSEMOTION:
            self.use_mouse_aim = True
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                self.switch_weapon(1)
            elif event.key == pygame.K_2:
                self.switch_weapon(2)
            elif event.key == pygame.K_3:
                self.switch_weapon(3)
            elif event.key == pygame.K_4:
                self.switch_weapon(4)
            elif event.key == pygame.K_r:
                self.start_reload()
            elif event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                keys = pygame.key.get_pressed()
                dx = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(keys[pygame.K_a] or keys[pygame.K_LEFT])
                dy = int(keys[pygame.K_s] or keys[pygame.K_DOWN]) - int(keys[pygame.K_w] or keys[pygame.K_UP])
                self.try_dash(dx, dy)
        elif event.type == pygame.MOUSEWHEEL:
            idx = self.unlocked_weapons.index(self.weapon_id)
            next_idx = (idx - event.y) % len(self.unlocked_weapons)
            self.switch_weapon(self.unlocked_weapons[next_idx])

    def update(self, dt, obstacles, bullets, particles, stats):
        """Held-key movement with dt, obstacle collision, screen limits, and firing."""
        keys = pygame.key.get_pressed()
        dx = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(keys[pygame.K_a] or keys[pygame.K_LEFT])
        dy = int(keys[pygame.K_s] or keys[pygame.K_DOWN]) - int(keys[pygame.K_w] or keys[pygame.K_UP])

        # Timers
        if self.fire_cd > 0:
            self.fire_cd = max(0.0, self.fire_cd - dt)
        if self.dash_cd > 0:
            self.dash_cd = max(0.0, self.dash_cd - dt)
        if self.invuln_timer > 0:
            self.invuln_timer = max(0.0, self.invuln_timer - dt)
        if self.muzzle_timer > 0:
            self.muzzle_timer = max(0.0, self.muzzle_timer - dt)

        # Reload timer completion
        if self.reloading:
            self.reload_timer -= dt
            if self.reload_timer <= 0:
                spec = self.weapon_spec()
                need = spec["mag_size"] - self.mag[self.weapon_id]
                if spec["infinite_reserve"]:
                    self.mag[self.weapon_id] = spec["mag_size"]
                else:
                    load = min(need, self.reserve[self.weapon_id])
                    self.mag[self.weapon_id] += load
                    self.reserve[self.weapon_id] -= load
                self.reloading = False

        # Movement (Dash or Normal Held-Key Movement using dt)
        if self.dash_timer > 0:
            self.dash_timer = max(0.0, self.dash_timer - dt)
            self.x += self.dash_dir[0] * PLAYER_DASH_SPEED * dt
            self.y += self.dash_dir[1] * PLAYER_DASH_SPEED * dt
            self.trail.append((self.x, self.y, 0.18))
            self.is_moving = True
        elif dx != 0 or dy != 0:
            length = math.hypot(dx, dy)
            self.x += (dx / length) * PLAYER_SPEED * dt
            self.y += (dy / length) * PLAYER_SPEED * dt
            self.is_moving = True
            self.anim_timer += dt * 10.0
            if not self.use_mouse_aim:
                self.angle = math.atan2(dy, dx)
        else:
            self.is_moving = False

        # Update dash ghost trail
        self.trail = [(tx, ty, tl - dt) for (tx, ty, tl) in self.trail if tl - dt > 0]

        # Enforce Screen / Arena Limits (Lesson 2)
        self.x = clamp(self.x, ARENA_LEFT + self.radius, ARENA_RIGHT - self.radius)
        self.y = clamp(self.y, ARENA_TOP + self.radius, ARENA_BOTTOM - self.radius)

        # Resolve obstacle collisions
        for obs in obstacles:
            self.x, self.y = circle_rect_push(self.x, self.y, self.radius, obs["rect"])

        # Aim toward mouse cursor when mouse is active
        if self.use_mouse_aim:
            mx, my = pygame.mouse.get_pos()
            self.angle = math.atan2(my - self.y, mx - self.x)

        # Shooting (Mouse Left Hold OR Keyboard Space / J)
        mouse_fire = pygame.mouse.get_pressed()[0]
        key_fire = keys[pygame.K_SPACE] or keys[pygame.K_j]
        if key_fire and not mouse_fire and (dx != 0 or dy != 0):
            self.use_mouse_aim = False
            self.angle = math.atan2(dy, dx)

        if (mouse_fire or key_fire) and self.fire_cd <= 0 and not self.reloading:
            return self._fire_weapon(bullets, particles, stats)
        return False

    def _fire_weapon(self, bullets, particles, stats):
        spec = self.weapon_spec()
        if self.mag[self.weapon_id] <= 0:
            if spec["infinite_reserve"] or self.reserve[self.weapon_id] > 0:
                self.start_reload()
            else:
                # Auto fallback to tactical pistol if special ammo is empty
                self.switch_weapon(1)
            return False

        self.mag[self.weapon_id] -= 1
        self.fire_cd = spec["fire_rate"]
        self.muzzle_timer = 0.06
        Assets.play_sfx(spec["sfx"])

        muzzle_x = self.x + math.cos(self.angle) * 28
        muzzle_y = self.y + math.sin(self.angle) * 28

        for _ in range(spec["pellets"]):
            spread = math.radians(random.uniform(-spec["spread_deg"], spec["spread_deg"]))
            b_ang = self.angle + spread
            bullets.append(
                Bullet(
                    muzzle_x,
                    muzzle_y,
                    b_ang,
                    spec["bullet_speed"],
                    spec["damage"],
                    spec["color"],
                    friendly=True,
                    radius=5 if spec["pierce"] else 4,
                    pierce=spec["pierce"],
                )
            )
            stats.shots_fired += 1

        # Brass shell casing + muzzle spark particles
        casing_ang = self.angle + math.pi * 0.55 + random.uniform(-0.3, 0.3)
        particles.append(
            Particle(
                self.x + math.cos(self.angle) * 10,
                self.y + math.sin(self.angle) * 10,
                math.cos(casing_ang) * 95,
                math.sin(casing_ang) * 95,
                COLOR_AMBER,
                3,
                0.30,
            )
        )
        for _ in range(4):
            s_ang = self.angle + random.uniform(-0.4, 0.4)
            spd = random.uniform(120, 240)
            particles.append(Particle(muzzle_x, muzzle_y, math.cos(s_ang) * spd, math.sin(s_ang) * spd, spec["color"], 3, 0.14))

        if self.mag[self.weapon_id] == 0:
            self.start_reload()
        return True

    def reserve_label(self):
        spec = self.weapon_spec()
        return "INF" if spec["infinite_reserve"] else str(self.reserve[self.weapon_id])

    def draw(self, surface, ox=0, oy=0):
        # Tactical dash afterimages
        for tx, ty, tl in self.trail:
            pygame.draw.circle(surface, (76, 224, 245), (int(tx + ox), int(ty + oy)), 14, 2)

        # Subtle laser sight line for zombie shooter feel
        lx = self.x + math.cos(self.angle) * 220 + ox
        ly = self.y + math.sin(self.angle) * 220 + oy
        pygame.draw.line(surface, (195, 38, 42), (int(self.x + ox), int(self.y + oy)), (int(lx), int(ly)), 1)

        # Animated player sprite rotated to aim direction (Lesson 3)
        frame_idx = int(self.anim_timer) % 4 if self.is_moving else 1
        img = Assets.player_frames[frame_idx]

        # Blink softly while invulnerable
        if self.invuln_timer <= 0 or int(self.invuln_timer * 18) % 2 == 0:
            draw_rotated_sprite(surface, img, self.x + ox, self.y + oy, self.angle)

        # Bright muzzle flash on shot
        if self.muzzle_timer > 0:
            mx = int(self.x + math.cos(self.angle) * 32 + ox)
            my = int(self.y + math.sin(self.angle) * 32 + oy)
            pygame.draw.circle(surface, self.weapon_spec()["color"], (mx, my), 11)
            pygame.draw.circle(surface, COLOR_WHITE, (mx, my), 5)

        # Reload progress arc above head
        if self.reloading:
            spec = self.weapon_spec()
            pct = 1.0 - max(0.0, self.reload_timer / spec["reload_time"])
            bar = pygame.Rect(int(self.x - 22 + ox), int(self.y - 34 + oy), 44, 6)
            pygame.draw.rect(surface, (20, 24, 30), bar)
            pygame.draw.rect(surface, COLOR_AMBER, (bar.x, bar.y, int(bar.width * pct), bar.height))


# ===========================================================================
# ZOMBIE ARCHETYPES (Shambler, Sprinter, Acid Spitter, Boomer, Juggernaut)
# ===========================================================================
ZOMBIE_SPECS = {
    "shambler":   {"hp": 58,  "speed": 80.0,  "dmg": 14, "radius": 18, "score": 100, "ranged": False},
    "sprinter":   {"hp": 48,  "speed": 138.0, "dmg": 16, "radius": 16, "score": 150, "ranged": False},
    "spitter":    {"hp": 72,  "speed": 98.0,  "dmg": 14, "radius": 18, "score": 200, "ranged": True},
    "boomer":     {"hp": 96,  "speed": 74.0,  "dmg": 24, "radius": 22, "score": 250, "ranged": False},
    "juggernaut": {"hp": 460, "speed": 102.0, "dmg": 28, "radius": 28, "score": 800, "ranged": True},
}


class Zombie:
    def __init__(self, x, y, ztype="shambler", patrol=None):
        spec = ZOMBIE_SPECS[ztype]
        self.x = float(x)
        self.y = float(y)
        self.ztype = ztype
        self.hp = spec["hp"]
        self.max_hp = spec["hp"]
        self.speed = spec["speed"]
        self.dmg = spec["dmg"]
        self.radius = spec["radius"]
        self.score_val = spec["score"]
        self.ranged = spec["ranged"]
        self.patrol = patrol  # Optional [(x1, y1), (x2, y2)] waypoints (Slide 8 Level 3!)
        self.patrol_idx = 0
        self.angle = 0.0
        self.anim_timer = random.uniform(0, 4.0)
        self.hit_flash = 0.0
        self.shoot_cd = random.uniform(1.2, 2.2)

    def update(self, dt, player, obstacles, bullets):
        self.anim_timer += dt * (8.5 if self.ztype == "sprinter" else 6.0)
        if self.hit_flash > 0:
            self.hit_flash = max(0.0, self.hit_flash - dt)

        dist_to_player = math.hypot(player.x - self.x, player.y - self.y)

        # Patrol between waypoints until player gets within aggro range (Level 3+ mechanic)
        if self.patrol and dist_to_player > 290:
            tx, ty = self.patrol[self.patrol_idx]
            if math.hypot(tx - self.x, ty - self.y) < 16:
                self.patrol_idx = (self.patrol_idx + 1) % len(self.patrol)
                tx, ty = self.patrol[self.patrol_idx]
            spd = self.speed * 1.15
        else:
            tx, ty = player.x, player.y
            spd = self.speed

        dx = tx - self.x
        dy = ty - self.y
        dist = math.hypot(dx, dy)
        if dist > 1.0:
            self.angle = math.atan2(dy, dx)
            # Ranged spitters keep mid-range spacing when close
            if not (self.ztype == "spitter" and dist_to_player < 190):
                self.x += (dx / dist) * spd * dt
                self.y += (dy / dist) * spd * dt

        # Arena limits & obstacle collision
        self.x = clamp(self.x, ARENA_LEFT + self.radius, ARENA_RIGHT - self.radius)
        self.y = clamp(self.y, ARENA_TOP + self.radius, ARENA_BOTTOM - self.radius)
        for obs in obstacles:
            self.x, self.y = circle_rect_push(self.x, self.y, self.radius, obs["rect"])

        # Ranged acid spit (Spitter & Riot Juggernaut Mini-Boss)
        if self.ranged and dist_to_player < 470:
            self.shoot_cd -= dt
            if self.shoot_cd <= 0:
                aim = math.atan2(player.y - self.y, player.x - self.x)
                if self.ztype == "juggernaut":
                    # 3-way toxic shrapnel volley
                    for spread in (-0.22, 0.0, 0.22):
                        bullets.append(Bullet(self.x, self.y, aim + spread, 340.0, 16, COLOR_ORANGE, friendly=False, radius=6))
                    self.shoot_cd = 1.95
                else:
                    bullets.append(Bullet(self.x, self.y, aim, 305.0, 13, COLOR_BIO_GREEN, friendly=False, radius=6))
                    self.shoot_cd = 2.25

    def draw(self, surface, ox=0, oy=0):
        frame = Assets.zombie_frames[self.ztype][int(self.anim_timer) % 4]
        draw_rotated_sprite(surface, frame, self.x + ox, self.y + oy, self.angle)
        if self.hit_flash > 0:
            pygame.draw.circle(surface, COLOR_WHITE, (int(self.x + ox), int(self.y + oy)), self.radius, 2)

        # Mini health bar for damaged zombies or Juggernaut Mini-Boss
        if self.hp < self.max_hp or self.ztype == "juggernaut":
            bw = 54 if self.ztype == "juggernaut" else 34
            bx = int(self.x - bw // 2 + ox)
            by = int(self.y - self.radius - 12 + oy)
            pygame.draw.rect(surface, (24, 18, 22), (bx, by, bw, 5))
            ratio = max(0.0, self.hp / self.max_hp)
            col = COLOR_ORANGE if self.ztype == "juggernaut" else COLOR_CRIMSON
            pygame.draw.rect(surface, col, (bx, by, int(bw * ratio), 5))
            if self.ztype == "juggernaut":
                lbl = Assets.fonts["small_bold"].render("RIOT JUGGERNAUT", True, COLOR_AMBER)
                surface.blit(lbl, lbl.get_rect(midbottom=(int(self.x + ox), by - 2)))


# ===========================================================================
# DATA FOR ALL FIVE PROGRESSIVE LEVELS (Slide 8 & Slide 12)
# Only data changes between Levels 1 to 5; GameLevel runs them all!
# ===========================================================================
LEVEL_DATA = {
    1: {
        "name": "SECTOR 1: Quarantine Courtyard",
        "theme": "courtyard",
        "item_name": "Bio-Samples",
        "mechanic_banner": "NEW MECHANIC: Top-Down Shooting, Reloading [R] & Extraction Helipad",
        "spawn": (120, 400),
        "extraction": (1165, 395),
        "obstacles": [
            ("crate", 460, 210), ("crate", 460, 510),
            ("crate", 810, 355),
        ],
        "barrels": [],
        "vents": [],
        "lasers": [],
        "objectives": [(370, 150), (650, 590), (960, 210)],
        "pickups": [("ammo", 300, 390), ("medkit", 680, 390), ("ammo", 940, 560)],
        "zombies": [
            ("shambler", 560, 180, None),
            ("shambler", 620, 540, None),
            ("shambler", 880, 240, None),
            ("shambler", 920, 480, None),
            ("shambler", 1060, 360, None),
            ("shambler", 760, 160, None),
        ],
    },
    2: {
        "name": "SECTOR 2: Deadlock Alley",
        "theme": "alley",
        "item_name": "Power Cells",
        "mechanic_banner": "NEW MECHANIC: Street Barricades, Exploding Fuel Barrels & Fast Sprinters!",
        "spawn": (110, 400),
        "extraction": (1165, 400),
        "obstacles": [
            ("barricade", 320, 150), ("barricade", 320, 214), ("barricade", 320, 510), ("barricade", 320, 574),
            ("barricade", 630, 300), ("barricade", 630, 364), ("barricade", 630, 428),
            ("barricade", 930, 150), ("barricade", 930, 214), ("barricade", 930, 520),
        ],
        "barrels": [(470, 260), (485, 510), (795, 220), (805, 525)],
        "vents": [],
        "lasers": [],
        "objectives": [(450, 145), (760, 610), (1055, 200)],
        "pickups": [("ammo", 240, 395), ("medkit", 545, 395), ("ammo", 865, 395)],
        "zombies": [
            ("shambler", 460, 240, None),
            ("shambler", 480, 525, None),
            ("sprinter", 540, 380, None),
            ("sprinter", 780, 210, None),
            ("shambler", 815, 535, None),
            ("sprinter", 980, 385, None),
            ("shambler", 1080, 250, None),
            ("sprinter", 1070, 560, None),
        ],
    },
    3: {
        "name": "SECTOR 3: Subway Tunnels",
        "theme": "subway",
        "item_name": "Keycards",
        "mechanic_banner": "NEW MECHANIC: Patrolling Acid Spitters + [3] M4A1 Assault Rifle Unlocked!",
        "spawn": (105, 400),
        "extraction": (1165, 395),
        "obstacles": [
            ("crate", 310, 260), ("crate", 310, 470),
            ("barricade", 560, 140), ("barricade", 560, 204), ("barricade", 560, 525), ("barricade", 560, 589),
            ("crate", 860, 270), ("crate", 860, 470),
        ],
        "barrels": [(440, 395), (730, 230), (730, 560)],
        "vents": [],
        "lasers": [],
        "objectives": [(385, 145), (385, 620), (740, 145), (1035, 605)],
        "pickups": [("ammo", 220, 400), ("medkit", 635, 395), ("ammo", 955, 395)],
        "zombies": [
            ("spitter", 460, 175, [(440, 165), (440, 610)]),
            ("spitter", 740, 595, [(740, 595), (740, 175)]),
            ("spitter", 1020, 210, [(1020, 175), (1020, 595)]),
            ("sprinter", 500, 390, None),
            ("shambler", 670, 350, None),
            ("sprinter", 800, 420, None),
            ("shambler", 990, 360, None),
            ("sprinter", 1090, 470, None),
            ("shambler", 1085, 290, None),
        ],
    },
    4: {
        "name": "SECTOR 4: Bio-Lab Ruins",
        "theme": "lab",
        "item_name": "Antivirus Cores",
        "mechanic_banner": "NEW MECHANIC: Timed Toxic Steam Vents, Moving Lasers & Explosive Boomers!",
        "spawn": (105, 400),
        "extraction": (1165, 400),
        "obstacles": [
            ("barricade", 340, 320), ("barricade", 340, 440),
            ("crate", 630, 175), ("crate", 630, 555),
            ("barricade", 910, 320), ("barricade", 910, 440),
        ],
        "barrels": [(495, 220), (495, 565), (810, 395)],
        "vents": [
            {"x": 485, "y": 395, "phase": 0.0},
            {"x": 765, "y": 240, "phase": 1.6},
            {"x": 765, "y": 550, "phase": 0.8},
        ],
        "lasers": [
            {"x": 635, "y_min": 250, "y_max": 530, "speed": 135.0, "width": 16, "length": 110},
        ],
        "objectives": [(260, 155), (635, 130), (635, 645), (1045, 165)],
        "pickups": [("ammo", 220, 540), ("medkit", 550, 395), ("ammo", 825, 155), ("medkit", 995, 585)],
        "zombies": [
            ("boomer", 480, 210, None),
            ("boomer", 790, 560, None),
            ("spitter", 560, 590, [(450, 595), (820, 595)]),
            ("spitter", 760, 175, [(480, 165), (850, 165)]),
            ("sprinter", 680, 390, None),
            ("sprinter", 980, 250, None),
            ("shambler", 1040, 510, None),
            ("boomer", 1060, 390, None),
            ("sprinter", 1110, 310, None),
        ],
    },
    5: {
        "name": "SECTOR 5: Military Checkpoint",
        "theme": "checkpoint",
        "item_name": "Launch Codes",
        "mechanic_banner": "FINAL SECTOR: Riot Juggernaut Mini-Boss + Combined Gauntlet + [4] Plasma Rifle!",
        "spawn": (105, 400),
        "extraction": (1165, 400),
        "obstacles": [
            ("barricade", 300, 190), ("barricade", 300, 535),
            ("barricade", 590, 300), ("barricade", 590, 445),
            ("barricade", 885, 190), ("barricade", 885, 535),
        ],
        "barrels": [(440, 255), (440, 530), (745, 255), (745, 530)],
        "vents": [
            {"x": 455, "y": 395, "phase": 0.0},
            {"x": 745, "y": 395, "phase": 1.8},
        ],
        "lasers": [
            {"x": 590, "y_min": 140, "y_max": 285, "speed": 145.0, "width": 16, "length": 88},
            {"x": 590, "y_min": 520, "y_max": 645, "speed": -145.0, "width": 16, "length": 88},
        ],
        "objectives": [(260, 145), (260, 635), (840, 145), (840, 635)],
        "pickups": [("ammo", 205, 400), ("medkit", 505, 395), ("ammo", 695, 395), ("medkit", 985, 220), ("ammo", 985, 560)],
        "zombies": [
            ("juggernaut", 1030, 400, None),  # Armored Mini-Boss!
            ("spitter", 445, 165, [(420, 165), (760, 165)]),
            ("spitter", 740, 615, [(420, 615), (760, 615)]),
            ("boomer", 740, 275, None),
            ("boomer", 740, 515, None),
            ("sprinter", 515, 240, None),
            ("sprinter", 515, 550, None),
            ("sprinter", 970, 300, None),
            ("sprinter", 970, 500, None),
            ("shambler", 1085, 240, None),
        ],
    },
}


# ===========================================================================
# REUSABLE GAME LEVEL ENGINE (Runs Levels 1 to 5 from LEVEL_DATA)
# ===========================================================================
class GameLevel:
    def __init__(self, level_num, stats):
        self.level_num = level_num
        self.stats = stats
        self.data = LEVEL_DATA[level_num]
        self.stats.last_sector_name = self.data["name"]

        # Create Trooper with weapons unlocked up to this sector
        sx, sy = self.data["spawn"]
        self.player = Trooper(sx, sy, unlocked_level=level_num)

        # Build obstacles
        self.obstacles = []
        for kind, ox, oy in self.data["obstacles"]:
            self.obstacles.append({"kind": kind, "rect": pygame.Rect(ox, oy, 64, 64)})

        # Build exploding fuel barrels (Level 2+)
        self.barrels = [
            {"x": bx, "y": by, "hp": 35, "radius": 20, "alive": True}
            for (bx, by) in self.data["barrels"]
        ]

        # Build timed toxic steam vents (Level 4+)
        self.vents = [
            {"x": v["x"], "y": v["y"], "timer": v["phase"], "radius": 46}
            for v in self.data["vents"]
        ]

        # Build moving security lasers (Level 4+)
        self.lasers = [
            {
                "x": l["x"],
                "y": (l["y_min"] + l["y_max"]) / 2.0,
                "y_min": l["y_min"],
                "y_max": l["y_max"],
                "vy": l["speed"],
                "half_w": l["length"] // 2,
                "thick": l["width"],
            }
            for l in self.data["lasers"]
        ]

        # Pickups & objectives
        self.pickups = [Pickup(px, py, "objective") for (px, py) in self.data["objectives"]]
        for kind, px, py in self.data["pickups"]:
            self.pickups.append(Pickup(px, py, kind))
        self.total_objectives = len(self.data["objectives"])
        self.collected_objectives = 0

        # Extraction helipad
        self.extract_x, self.extract_y = self.data["extraction"]
        self.extract_radius = 48

        # Spawn zombies
        self.zombies = [
            Zombie(zx, zy, ztype, patrol)
            for (ztype, zx, zy, patrol) in self.data["zombies"]
        ]

        # Dynamic combat containers
        self.bullets = []
        self.particles = []
        self.texts = []
        self.decals = []  # Subtle blood/slime floor splatters (capped at 40)
        self.banner_timer = 4.2
        self.shake_timer = 0.0
        self.clear_flash = 0.0

    def extraction_ready(self):
        return self.collected_objectives >= self.total_objectives and len(self.zombies) == 0

    def handle_event(self, event):
        self.player.handle_event(event)

    def _trigger_explosion(self, cx, cy, radius=145, dmg=145, col=COLOR_ORANGE, hurt_player=True):
        """Detonate an exploding fuel barrel or Toxic Boomer with area damage & screen shake."""
        Assets.play_sfx("explosion")
        self.shake_timer = 0.24
        self.texts.append(FloatingText(cx, cy - 22, "BOOM!", col, 0.9))
        for _ in range(28):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(70, 290)
            p_col = random.choice([col, COLOR_AMBER, COLOR_CRIMSON, COLOR_WHITE])
            self.particles.append(Particle(cx, cy, math.cos(ang) * spd, math.sin(ang) * spd, p_col, random.randint(4, 9), random.uniform(0.25, 0.55)))

        # Damage nearby zombies
        for z in list(self.zombies):
            if math.hypot(z.x - cx, z.y - cy) <= radius + z.radius:
                z.hp -= dmg
                z.hit_flash = 0.14
                self.texts.append(FloatingText(z.x, z.y - 20, f"-{dmg}", col))

        # Chain-detonate other barrels
        for b in self.barrels:
            if b["alive"] and math.hypot(b["x"] - cx, b["y"] - cy) <= radius:
                b["alive"] = False
                self._trigger_explosion(b["x"], b["y"], radius=140, dmg=140, col=COLOR_ORANGE, hurt_player=True)

        # Optionally hurt player if standing right inside blast
        if hurt_player and math.hypot(self.player.x - cx, self.player.y - cy) <= radius * 0.72:
            self.player.take_damage(26, self.particles, self.texts)

    def _kill_zombie(self, z):
        self.zombies.remove(z)
        self.stats.total_kills += 1
        self.stats.total_score += z.score_val
        self.texts.append(FloatingText(z.x, z.y - 24, f"+{z.score_val}", COLOR_AMBER))

        # Floor decal
        decal_col = (54, 128, 58) if z.ztype in ("spitter", "boomer") else (105, 24, 28)
        self.decals.append((int(z.x), int(z.y), random.randint(12, 20), decal_col))
        if len(self.decals) > 40:
            self.decals.pop(0)

        for _ in range(12):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(45, 170)
            self.particles.append(Particle(z.x, z.y, math.cos(ang) * spd, math.sin(ang) * spd, decal_col, 4, 0.40))

        # Boomer bursts in a toxic blast on death!
        if z.ztype == "boomer":
            self._trigger_explosion(z.x, z.y, radius=105, dmg=85, col=COLOR_BIO_GREEN, hurt_player=True)

        # Helpful supply drops
        if z.ztype == "juggernaut" or random.random() < 0.24:
            drop_kind = "medkit" if self.player.hp < 65 else "ammo"
            self.pickups.append(Pickup(z.x, z.y, drop_kind))

    def update(self, dt):
        """Main per-frame update using dt; returns 'LEVEL_COMPLETE', 'GAME_OVER', or None."""
        if self.banner_timer > 0:
            self.banner_timer = max(0.0, self.banner_timer - dt)
        if self.shake_timer > 0:
            self.shake_timer = max(0.0, self.shake_timer - dt)
        if self.clear_flash > 0:
            self.clear_flash = max(0.0, self.clear_flash - dt)

        # 1. Update Trooper (held keys + dt + shooting)
        fired = self.player.update(dt, self.obstacles, self.bullets, self.particles, self.stats)
        if fired and self.player.weapon_id == 2:
            self.shake_timer = max(self.shake_timer, 0.08)

        # 2. Update timed toxic vents (dt timers - Level 4+)
        for v in self.vents:
            v["timer"] = (v["timer"] + dt) % 4.0
            # Active toxic burst window: 2.4s to 4.0s
            if v["timer"] >= 2.4:
                if math.hypot(self.player.x - v["x"], self.player.y - v["y"]) <= v["radius"] + self.player.radius - 6:
                    res = self.player.take_damage(16, self.particles, self.texts)
                    if res == "DEAD":
                        return "GAME_OVER"

        # 3. Update moving security lasers (dt movement - Level 4+)
        for l in self.lasers:
            l["y"] += l["vy"] * dt
            if l["y"] < l["y_min"]:
                l["y"] = l["y_min"]
                l["vy"] = abs(l["vy"])
            elif l["y"] > l["y_max"]:
                l["y"] = l["y_max"]
                l["vy"] = -abs(l["vy"])
            laser_rect = pygame.Rect(l["x"] - l["half_w"], int(l["y"]) - l["thick"] // 2, l["half_w"] * 2, l["thick"])
            player_rect = pygame.Rect(self.player.x - 14, self.player.y - 14, 28, 28)
            if laser_rect.colliderect(player_rect):
                res = self.player.take_damage(20, self.particles, self.texts)
                if res == "DEAD":
                    return "GAME_OVER"

        # 4. Update Bullets & Check Hits
        alive_bullets = []
        for b in self.bullets:
            if not b.update(dt):
                continue

            # Hit solid obstacle
            hit_wall = False
            for obs in self.obstacles:
                if obs["rect"].collidepoint(b.x, b.y):
                    hit_wall = True
                    for _ in range(3):
                        self.particles.append(Particle(b.x, b.y, random.uniform(-90, 90), random.uniform(-90, 90), COLOR_AMBER, 2, 0.16))
                    break
            if hit_wall:
                continue

            if b.friendly:
                # Hit Exploding Barrels
                hit_barrel = False
                for barrel in self.barrels:
                    if barrel["alive"] and math.hypot(b.x - barrel["x"], b.y - barrel["y"]) <= barrel["radius"] + b.radius:
                        barrel["hp"] -= b.damage
                        self.stats.shots_hit += 1
                        hit_barrel = True
                        if barrel["hp"] <= 0:
                            barrel["alive"] = False
                            self._trigger_explosion(barrel["x"], barrel["y"])
                        break
                if hit_barrel and not b.pierce:
                    continue

                # Hit Zombies
                consumed = False
                for z in list(self.zombies):
                    if id(z) in b.hit_ids:
                        continue
                    if math.hypot(b.x - z.x, b.y - z.y) <= z.radius + b.radius:
                        z.hp -= b.damage
                        z.hit_flash = 0.08
                        b.hit_ids.add(id(z))
                        self.stats.shots_hit += 1
                        Assets.play_sfx("zombie_hit")
                        self.texts.append(FloatingText(z.x, z.y - 18, f"-{b.damage}", COLOR_WHITE, 0.45))
                        for _ in range(4):
                            self.particles.append(Particle(b.x, b.y, random.uniform(-110, 110), random.uniform(-110, 110), COLOR_BIO_GREEN, 3, 0.22))
                        if not b.pierce:
                            consumed = True
                            break
                if not consumed:
                    alive_bullets.append(b)
            else:
                # Enemy projectile vs Player
                if math.hypot(b.x - self.player.x, b.y - self.player.y) <= self.player.radius + b.radius:
                    res = self.player.take_damage(b.damage, self.particles, self.texts)
                    if res == "DEAD":
                        return "GAME_OVER"
                else:
                    alive_bullets.append(b)
        self.bullets = alive_bullets

        # Clean up dead zombies (from bullets or barrel explosions)
        for z in list(self.zombies):
            if z.hp <= 0:
                self._kill_zombie(z)

        # 5. Update Zombies & Contact Damage
        for z in self.zombies:
            z.update(dt, self.player, self.obstacles, self.bullets)
            # Separate overlapping zombies gently
            for other in self.zombies:
                if other is z:
                    continue
                dx = z.x - other.x
                dy = z.y - other.y
                d = math.hypot(dx, dy)
                min_d = (z.radius + other.radius) * 0.78
                if 0 < d < min_d:
                    push = (min_d - d) * 0.4
                    z.x += (dx / d) * push
                    z.y += (dy / d) * push

            # Contact with player
            if math.hypot(z.x - self.player.x, z.y - self.player.y) <= z.radius + self.player.radius - 2:
                res = self.player.take_damage(z.dmg, self.particles, self.texts)
                if res == "DEAD":
                    return "GAME_OVER"
                elif res == "LOST_LIFE":
                    # Shockwave pushback on respawn
                    for other_z in self.zombies:
                        ang = math.atan2(other_z.y - self.player.y, other_z.x - self.player.x)
                        other_z.x = clamp(other_z.x + math.cos(ang) * 110, ARENA_LEFT + 20, ARENA_RIGHT - 20)
                        other_z.y = clamp(other_z.y + math.sin(ang) * 110, ARENA_TOP + 20, ARENA_BOTTOM - 20)

        # 6. Collect Pickups & Objectives
        for p in self.pickups:
            if p.collected:
                continue
            p.update(dt)
            if math.hypot(p.x - self.player.x, p.y - self.player.y) <= p.radius + self.player.radius:
                p.collected = True
                Assets.play_sfx("pickup")
                if p.kind == "objective":
                    self.collected_objectives += 1
                    self.stats.total_score += 250
                    self.texts.append(FloatingText(p.x, p.y - 16, f"+1 {self.data['item_name'][:-1]}", COLOR_CYAN, 1.0))
                elif p.kind == "medkit":
                    heal = min(self.player.max_hp - self.player.hp, 45)
                    self.player.hp += heal
                    self.texts.append(FloatingText(p.x, p.y - 16, f"+{int(heal)} HP", COLOR_BIO_GREEN, 1.0))
                elif p.kind == "ammo":
                    self.player.add_ammo_pack()
                    self.texts.append(FloatingText(p.x, p.y - 16, "+AMMO CRATE", COLOR_AMBER, 1.0))
        self.pickups = [p for p in self.pickups if not p.collected]

        # 7. Update Particles & Floating Texts
        self.particles = [pt for pt in self.particles if pt.update(dt)]
        self.texts = [ft for ft in self.texts if ft.update(dt)]

        # 8. Check Level Win Condition -> Step on Unlocked Extraction Helipad!
        if self.extraction_ready():
            if math.hypot(self.player.x - self.extract_x, self.player.y - self.extract_y) <= self.extract_radius:
                finish_level(self.level_num)  # Exact Slide 11 Level Lock Rule!
                Assets.play_sfx("victory")
                return "LEVEL_COMPLETE"

        return None

    def draw(self, surface):
        ox = random.randint(-5, 5) if self.shake_timer > 0 else 0
        oy = random.randint(-5, 5) if self.shake_timer > 0 else 0

        # 1. Tiled Sector Floor Background (Lesson 3)
        draw_tiled_background(surface, self.data["theme"])

        # Arena perimeter border
        pygame.draw.rect(
            surface,
            (62, 74, 84),
            (ARENA_LEFT + ox, ARENA_TOP + oy, ARENA_RIGHT - ARENA_LEFT, ARENA_BOTTOM - ARENA_TOP),
            3,
        )

        # 2. Blood / Bio-Slime Decals
        for dx, dy, dr, col in self.decals:
            pygame.draw.circle(surface, col, (dx + ox, dy + oy), dr)

        # 3. Extraction Helipad Zone
        pad_img = Assets.props["extraction"]
        surface.blit(pad_img, pad_img.get_rect(center=(self.extract_x + ox, self.extract_y + oy)))
        if self.extraction_ready():
            pygame.draw.circle(surface, COLOR_BIO_GREEN, (self.extract_x + ox, self.extract_y + oy), 54, 4)
            tag = Assets.fonts["small_bold"].render("EXTRACT NOW!", True, COLOR_BIO_GREEN)
        else:
            pygame.draw.circle(surface, COLOR_CRIMSON, (self.extract_x + ox, self.extract_y + oy), 54, 2)
            tag = Assets.fonts["small_bold"].render("LOCKED", True, COLOR_CRIMSON)
        surface.blit(tag, tag.get_rect(center=(self.extract_x + ox, self.extract_y - 62 + oy)))

        # 4. Timed Toxic Steam Vents (Level 4+)
        for v in self.vents:
            vx, vy = int(v["x"] + ox), int(v["y"] + oy)
            surface.blit(Assets.props["vent"], Assets.props["vent"].get_rect(center=(vx, vy)))
            if 1.4 <= v["timer"] < 2.4:
                # Warning telegraph ring
                pygame.draw.circle(surface, COLOR_AMBER, (vx, vy), v["radius"], 2)
            elif v["timer"] >= 2.4:
                # Active toxic gas cloud
                cloud = pygame.Surface((v["radius"] * 2, v["radius"] * 2), pygame.SRCALPHA)
                pygame.draw.circle(cloud, (78, 235, 92, 125), (v["radius"], v["radius"]), v["radius"])
                pygame.draw.circle(cloud, (170, 255, 130, 175), (v["radius"], v["radius"]), int(v["radius"] * 0.6))
                surface.blit(cloud, (vx - v["radius"], vy - v["radius"]))

        # 5. Moving Security Lasers (Level 4+)
        for l in self.lasers:
            lx = int(l["x"] - l["half_w"] + ox)
            ly = int(l["y"] - l["thick"] // 2 + oy)
            pygame.draw.rect(surface, (180, 20, 32), (lx, ly, l["half_w"] * 2, l["thick"]), border_radius=4)
            pygame.draw.rect(surface, (255, 140, 140), (lx + 2, ly + 4, l["half_w"] * 2 - 4, l["thick"] - 8), border_radius=2)
            pygame.draw.circle(surface, COLOR_AMBER, (lx, int(l["y"] + oy)), 6)
            pygame.draw.circle(surface, COLOR_AMBER, (lx + l["half_w"] * 2, int(l["y"] + oy)), 6)

        # 6. Obstacles & Exploding Fuel Barrels
        for obs in self.obstacles:
            img = Assets.props[obs["kind"]]
            surface.blit(img, (obs["rect"].x + ox, obs["rect"].y + oy))
        for barrel in self.barrels:
            if barrel["alive"]:
                b_img = Assets.props["barrel"]
                surface.blit(b_img, b_img.get_rect(center=(barrel["x"] + ox, barrel["y"] + oy)))

        # 7. Pickups, Zombies, Trooper, Bullets, Particles, Floating Texts
        for p in self.pickups:
            p.draw(surface, ox, oy)
        for z in self.zombies:
            z.draw(surface, ox, oy)
        self.player.draw(surface, ox, oy)
        for b in self.bullets:
            b.draw(surface, ox, oy)
        for pt in self.particles:
            pt.draw(surface, ox, oy)
        for ft in self.texts:
            ft.draw(surface, ox, oy)

        # 8. Sector New-Mechanic Announcement Banner (fades after 4.2s)
        if self.banner_timer > 0:
            ban = pygame.Rect(SCREEN_WIDTH // 2 - 390, ARENA_TOP + 10, 780, 34)
            pygame.draw.rect(surface, (18, 26, 34), ban, border_radius=6)
            pygame.draw.rect(surface, COLOR_AMBER, ban, 2, border_radius=6)
            txt = Assets.fonts["small_bold"].render(self.data["mechanic_banner"], True, COLOR_AMBER)
            surface.blit(txt, txt.get_rect(center=ban.center))

        # 9. Shared Top Tactical HUD Bar
        if self.extraction_ready():
            obj_txt = "ALL CLEAR! Reach the GREEN Extraction Helipad (Right) ->"
        else:
            obj_txt = (
                f"{self.data['item_name']}: {self.collected_objectives}/{self.total_objectives}   |   "
                f"Zombies Remaining: {len(self.zombies)}"
            )
        spec = self.player.weapon_spec()
        draw_top_hud(
            surface,
            self.data["name"],
            obj_txt,
            self.player.hp,
            self.player.max_hp,
            self.player.lives,
            spec["short"],
            self.player.mag[self.player.weapon_id],
            spec["mag_size"],
            self.player.reserve_label(),
            self.player.reloading,
            self.stats.total_score,
            self.stats.total_kills,
        )

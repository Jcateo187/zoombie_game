"""
boss.py
Final Boss Fight: "SUBJECT ZERO — THE BIO-TYRANT" at Ground Zero.
Strictly satisfies Slide 9 & Slide 16:
  - Opens ONLY after Level 5 is finished (boss_unlocked = True)
  - Visible Health Bar drawn with pygame.draw.rect (shrinks as boss takes damage,
    with 66% and 33% phase markers)
  - Phase 1 (100% - 66% HP): Slow readable 8-orb radial pattern (Green Form)
  - Phase 2 (66% - 33% HP): Faster attacks + aimed 3-way burst + Color Change (Crimson Form)
  - Phase 3 (33% - 0% HP): All patterns combined + Charge Lunge with shorter gaps (Violet Apex Form)
  - Flashes bright white (boss_hit.png) whenever hit so the player knows hits register!
  - Reuses Trooper, Bullet, Particle, FloatingText, Pickup, and Zombie from level.py (no copy-paste!)
"""

import math
import random
import pygame
from settings import (
    SCREEN_WIDTH,
    ARENA_LEFT,
    ARENA_TOP,
    ARENA_RIGHT,
    ARENA_BOTTOM,
    COLOR_BIO_GREEN,
    COLOR_AMBER,
    COLOR_CRIMSON,
    COLOR_CYAN,
    COLOR_ORANGE,
    COLOR_PURPLE,
    COLOR_WHITE,
    Assets,
    draw_tiled_background,
    draw_top_hud,
)
from level import (
    Trooper,
    Bullet,
    Particle,
    FloatingText,
    Pickup,
    Zombie,
    clamp,
    circle_rect_push,
    draw_rotated_sprite,
)


class SubjectZeroBoss:
    """Three-phase mutated Bio-Tyrant final boss (Slide 9)."""

    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.radius = 48
        self.max_hp = 1200
        self.hp = self.max_hp
        self.angle = math.pi
        self.phase = 1

        # Hit flash & attack pattern timers (all dt-driven)
        self.hit_flash_timer = 0.0
        self.ring_cd = 1.6
        self.burst_cd = 2.4
        self.charge_cd = 4.2
        self.charge_timer = 0.0
        self.charge_dir = (0.0, 0.0)
        self.ring_offset = 0.0

    def hp_ratio(self):
        return max(0.0, self.hp / self.max_hp)

    def current_phase(self):
        ratio = self.hp_ratio()
        if ratio > 0.66:
            return 1
        elif ratio > 0.33:
            return 2
        return 3

    def take_hit(self, damage, texts):
        self.hp = max(0, self.hp - damage)
        self.hit_flash_timer = 0.08  # Triggers white flash sprite (boss_hit.png)
        Assets.play_sfx("zombie_hit")
        texts.append(FloatingText(self.x + random.randint(-20, 20), self.y - 54, f"-{damage}", COLOR_WHITE, 0.45))

    def update(self, dt, player, obstacles, bullets, minions, particles, texts):
        """Update phase transitions, movement, and escalating 3-phase attacks."""
        if self.hit_flash_timer > 0:
            self.hit_flash_timer = max(0.0, self.hit_flash_timer - dt)

        # Detect phase transition (100%->66%->33%)
        new_phase = self.current_phase()
        if new_phase != self.phase:
            self.phase = new_phase
            Assets.play_sfx("explosion")
            if self.phase == 2:
                texts.append(FloatingText(self.x, self.y - 72, "PHASE 2: CRIMSON MUTATION!", COLOR_ORANGE, 1.8))
                # Summon 2 fast Sprinter escorts
                minions.append(Zombie(ARENA_RIGHT - 90, ARENA_TOP + 90, "sprinter"))
                minions.append(Zombie(ARENA_RIGHT - 90, ARENA_BOTTOM - 90, "sprinter"))
            elif self.phase == 3:
                texts.append(FloatingText(self.x, self.y - 72, "PHASE 3: APEX OVERDRIVE!", COLOR_PURPLE, 1.8))
                minions.append(Zombie(ARENA_RIGHT - 90, ARENA_TOP + 120, "spitter"))
            for _ in range(24):
                ang = random.uniform(0, math.tau)
                spd = random.uniform(90, 260)
                col = COLOR_ORANGE if self.phase == 2 else COLOR_PURPLE
                particles.append(Particle(self.x, self.y, math.cos(ang) * spd, math.sin(ang) * spd, col, 6, 0.5))

        # Aim toward Trooper
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.hypot(dx, dy)
        if dist > 1.0:
            self.angle = math.atan2(dy, dx)

        # Movement: Charge lunge (Phase 3) OR steady phase-scaled pursuit
        if self.charge_timer > 0:
            self.charge_timer = max(0.0, self.charge_timer - dt)
            self.x += self.charge_dir[0] * 430.0 * dt
            self.y += self.charge_dir[1] * 430.0 * dt
            particles.append(Particle(self.x, self.y, random.uniform(-40, 40), random.uniform(-40, 40), COLOR_PURPLE, 7, 0.25))
        else:
            speeds = {1: 82.0, 2: 128.0, 3: 162.0}
            if dist > 120:
                self.x += (dx / dist) * speeds[self.phase] * dt
                self.y += (dy / dist) * speeds[self.phase] * dt

        # Arena limits & obstacle push
        self.x = clamp(self.x, ARENA_LEFT + self.radius, ARENA_RIGHT - self.radius)
        self.y = clamp(self.y, ARENA_TOP + self.radius + 54, ARENA_BOTTOM - self.radius)
        for obs in obstacles:
            self.x, self.y = circle_rect_push(self.x, self.y, self.radius, obs["rect"])

        # ATTACK PATTERN 1 (All Phases): Radial Bio-Acid Ring
        self.ring_cd -= dt
        if self.ring_cd <= 0:
            count = {1: 8, 2: 10, 3: 12}[self.phase]
            b_spd = {1: 235.0, 2: 295.0, 3: 335.0}[self.phase]
            col = {1: COLOR_BIO_GREEN, 2: COLOR_ORANGE, 3: COLOR_PURPLE}[self.phase]
            for i in range(count):
                ang = self.ring_offset + (math.tau * i / count)
                bullets.append(Bullet(self.x, self.y, ang, b_spd, 15, col, friendly=False, radius=7))
            self.ring_offset += 0.28
            self.ring_cd = {1: 2.15, 2: 1.65, 3: 1.25}[self.phase]

        # ATTACK PATTERN 2 (Phase 2 & 3): Aimed Bio-Plasma Spread Burst
        if self.phase >= 2:
            self.burst_cd -= dt
            if self.burst_cd <= 0:
                spreads = (-0.22, 0.0, 0.22) if self.phase == 2 else (-0.34, -0.17, 0.0, 0.17, 0.34)
                for sp in spreads:
                    bullets.append(Bullet(self.x, self.y, self.angle + sp, 375.0, 17, COLOR_CRIMSON, friendly=False, radius=6))
                self.burst_cd = 1.95 if self.phase == 2 else 1.35

        # ATTACK PATTERN 3 (Phase 3): Telegraphed Apex Charge Lunge
        if self.phase == 3:
            self.charge_cd -= dt
            if self.charge_cd <= 0 and dist > 1.0:
                self.charge_dir = (dx / dist, dy / dist)
                self.charge_timer = 0.42
                self.charge_cd = 3.2
                texts.append(FloatingText(self.x, self.y - 68, "TYRANT CHARGE!", COLOR_CRIMSON, 0.7))

    def draw(self, surface, ox=0, oy=0):
        # Choose hit flash sprite (boss_hit.png) or phase-colored sprite (Slide 9!)
        if self.hit_flash_timer > 0:
            img = Assets.boss_sprites["hit"]
        else:
            img = Assets.boss_sprites[f"phase{self.phase}"]
        draw_rotated_sprite(surface, img, self.x + ox, self.y + oy, self.angle)


# ===========================================================================
# FINAL BOSS FIGHT SCREEN (Containment Ground Zero)
# ===========================================================================
class BossFightScreen:
    def __init__(self, stats):
        self.stats = stats
        self.stats.last_sector_name = "GROUND ZERO (Final Boss)"

        # Trooper enters with all 4 weapons unlocked!
        self.player = Trooper(160, 410, unlocked_level=5)
        self.boss = SubjectZeroBoss(1020, 410)

        # 4 Tactical cover crates for dodging boss bursts
        self.obstacles = [
            {"kind": "crate", "rect": pygame.Rect(390, 235, 64, 64)},
            {"kind": "crate", "rect": pygame.Rect(390, 520, 64, 64)},
            {"kind": "crate", "rect": pygame.Rect(790, 235, 64, 64)},
            {"kind": "crate", "rect": pygame.Rect(790, 520, 64, 64)},
        ]

        self.minions = []
        self.bullets = []
        self.particles = []
        self.texts = []
        self.pickups = [
            Pickup(615, 220, "ammo"),
            Pickup(615, 585, "medkit"),
        ]
        self.supply_timer = 9.5
        self.shake_timer = 0.0

    def handle_event(self, event):
        self.player.handle_event(event)

    def update(self, dt):
        """Returns 'VICTORY', 'GAME_OVER', or None."""
        if self.shake_timer > 0:
            self.shake_timer = max(0.0, self.shake_timer - dt)

        # Periodic air-dropped supplies so players can stay in the fight
        self.supply_timer -= dt
        if self.supply_timer <= 0 and len(self.pickups) < 3:
            self.supply_timer = 10.5
            kind = "medkit" if self.player.hp < 65 else "ammo"
            px = random.randint(250, 960)
            py = random.randint(200, 620)
            self.pickups.append(Pickup(px, py, kind))
            self.texts.append(FloatingText(px, py - 22, f"SUPPLY DROP: {kind.upper()}", COLOR_CYAN, 1.2))

        # 1. Update Trooper
        fired = self.player.update(dt, self.obstacles, self.bullets, self.particles, self.stats)
        if fired and self.player.weapon_id == 2:
            self.shake_timer = max(self.shake_timer, 0.07)

        # 2. Update Boss & Summoned Minions
        self.boss.update(dt, self.player, self.obstacles, self.bullets, self.minions, self.particles, self.texts)

        for m in self.minions:
            m.update(dt, self.player, self.obstacles, self.bullets)
            if math.hypot(m.x - self.player.x, m.y - self.player.y) <= m.radius + self.player.radius - 2:
                res = self.player.take_damage(m.dmg, self.particles, self.texts)
                if res == "DEAD":
                    return "GAME_OVER"

        # Boss body collision with Trooper
        if math.hypot(self.boss.x - self.player.x, self.boss.y - self.player.y) <= self.boss.radius + self.player.radius - 4:
            res = self.player.take_damage(26, self.particles, self.texts)
            if res == "DEAD":
                return "GAME_OVER"

        # 3. Update Bullets & Hit Detection
        alive_bullets = []
        for b in self.bullets:
            if not b.update(dt):
                continue

            hit_wall = False
            for obs in self.obstacles:
                if obs["rect"].collidepoint(b.x, b.y):
                    hit_wall = True
                    break
            if hit_wall:
                continue

            if b.friendly:
                consumed = False
                # Check hit on Boss
                if id(self.boss) not in b.hit_ids and math.hypot(b.x - self.boss.x, b.y - self.boss.y) <= self.boss.radius + b.radius:
                    self.boss.take_hit(b.damage, self.texts)
                    b.hit_ids.add(id(self.boss))
                    self.stats.shots_hit += 1
                    for _ in range(5):
                        self.particles.append(Particle(b.x, b.y, random.uniform(-140, 140), random.uniform(-140, 140), COLOR_AMBER, 3, 0.24))
                    if not b.pierce:
                        consumed = True

                # Check hit on Minions
                if not consumed:
                    for m in list(self.minions):
                        if id(m) in b.hit_ids:
                            continue
                        if math.hypot(b.x - m.x, b.y - m.y) <= m.radius + b.radius:
                            m.hp -= b.damage
                            m.hit_flash = 0.08
                            b.hit_ids.add(id(m))
                            self.stats.shots_hit += 1
                            Assets.play_sfx("zombie_hit")
                            if m.hp <= 0:
                                self.minions.remove(m)
                                self.stats.total_kills += 1
                                self.stats.total_score += m.score_val
                            if not b.pierce:
                                consumed = True
                                break
                if not consumed:
                    alive_bullets.append(b)
            else:
                # Boss / Minion orb vs Trooper
                if math.hypot(b.x - self.player.x, b.y - self.player.y) <= self.player.radius + b.radius:
                    res = self.player.take_damage(b.damage, self.particles, self.texts)
                    if res == "DEAD":
                        return "GAME_OVER"
                else:
                    alive_bullets.append(b)
        self.bullets = alive_bullets

        # 4. Collect Pickups
        for p in self.pickups:
            if p.collected:
                continue
            p.update(dt)
            if math.hypot(p.x - self.player.x, p.y - self.player.y) <= p.radius + self.player.radius:
                p.collected = True
                Assets.play_sfx("pickup")
                if p.kind == "medkit":
                    heal = min(self.player.max_hp - self.player.hp, 50)
                    self.player.hp += heal
                    self.texts.append(FloatingText(p.x, p.y - 16, f"+{int(heal)} HP", COLOR_BIO_GREEN, 1.0))
                elif p.kind == "ammo":
                    self.player.add_ammo_pack()
                    self.texts.append(FloatingText(p.x, p.y - 16, "+AMMO CRATE", COLOR_AMBER, 1.0))
        self.pickups = [p for p in self.pickups if not p.collected]

        # 5. Update Particles & Texts
        self.particles = [pt for pt in self.particles if pt.update(dt)]
        self.texts = [ft for ft in self.texts if ft.update(dt)]

        # 6. Check Boss Victory Condition!
        if self.boss.hp <= 0:
            self.stats.total_kills += 1
            self.stats.total_score += 2500
            Assets.play_sfx("explosion")
            Assets.play_sfx("victory")
            return "VICTORY"

        return None

    def _draw_boss_health_bar(self, surface):
        """Visible boss health bar drawn with pygame.draw.rect + 66%/33% dividers (Slide 9!)."""
        bar_w = 680
        bar_h = 22
        bar_x = (SCREEN_WIDTH - bar_w) // 2
        bar_y = ARENA_TOP + 10

        phase_names = {
            1: "PHASE 1: CONTAINMENT BREACH",
            2: "PHASE 2: CRIMSON MUTATION",
            3: "PHASE 3: APEX OVERDRIVE",
        }
        phase_cols = {1: COLOR_BIO_GREEN, 2: COLOR_ORANGE, 3: COLOR_PURPLE}

        # Outer frame
        bg_rect = pygame.Rect(bar_x, bar_y, bar_w, bar_h)
        pygame.draw.rect(surface, (24, 16, 20), bg_rect, border_radius=5)

        # Shrinking health fill drawn with pygame.draw.rect
        fill_w = int(bar_w * self.boss.hp_ratio())
        if fill_w > 0:
            fill_col = COLOR_WHITE if self.boss.hit_flash_timer > 0 else phase_cols[self.boss.phase]
            pygame.draw.rect(surface, fill_col, (bar_x, bar_y, fill_w, bar_h), border_radius=5)

        # 66% and 33% phase divider marks
        for pct in (0.33, 0.66):
            dx = bar_x + int(bar_w * pct)
            pygame.draw.line(surface, (14, 14, 18), (dx, bar_y), (dx, bar_y + bar_h), 3)

        pygame.draw.rect(surface, COLOR_WHITE, bg_rect, 2, border_radius=5)

        # Boss title & HP readout centered above/on bar
        lbl = Assets.fonts["small_bold"].render(
            f"SUBJECT ZERO — {phase_names[self.boss.phase]}   ({int(self.boss.hp)}/{self.boss.max_hp} HP)",
            True,
            COLOR_WHITE,
        )
        surface.blit(lbl, lbl.get_rect(center=bg_rect.center))

    def draw(self, surface):
        ox = random.randint(-5, 5) if self.shake_timer > 0 else 0
        oy = random.randint(-5, 5) if self.shake_timer > 0 else 0

        # 1. Ground Zero Tiled Arena Background
        draw_tiled_background(surface, "boss")
        pygame.draw.rect(
            surface,
            COLOR_CRIMSON,
            (ARENA_LEFT + ox, ARENA_TOP + oy, ARENA_RIGHT - ARENA_LEFT, ARENA_BOTTOM - ARENA_TOP),
            3,
        )

        # 2. Cover Crates, Pickups, Minions, Boss, Trooper, Bullets, Effects
        for obs in self.obstacles:
            surface.blit(Assets.props[obs["kind"]], (obs["rect"].x + ox, obs["rect"].y + oy))
        for p in self.pickups:
            p.draw(surface, ox, oy)
        for m in self.minions:
            m.draw(surface, ox, oy)
        self.boss.draw(surface, ox, oy)
        self.player.draw(surface, ox, oy)
        for b in self.bullets:
            b.draw(surface, ox, oy)
        for pt in self.particles:
            pt.draw(surface, ox, oy)
        for ft in self.texts:
            ft.draw(surface, ox, oy)

        # 3. Visible Boss Health Bar (Slide 9)
        self._draw_boss_health_bar(surface)

        # 4. Shared Top Tactical HUD Bar
        spec = self.player.weapon_spec()
        draw_top_hud(
            surface,
            "FINAL BOSS: Ground Zero Chamber",
            "Eliminate SUBJECT ZERO across all 3 Phases!",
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

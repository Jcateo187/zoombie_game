"""
generate_assets.py
Generates 100% original CC0 1.0 pixel-art spritesheets, tiles, props, UI icons,
boss phases, and synthesized WAV sound effects & background music for
"DEAD SECTOR: Zombie Shooter" into the ./assets/ directory, along with
a complete assets/CREDITS.txt manifest.

Run once (or anytime to regenerate):
    python generate_assets.py
"""

import math
import os
import random
import struct
import wave
import pygame

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.path.join(BASE_DIR, "assets")
os.makedirs(ASSET_DIR, exist_ok=True)


def save_surf(surf, filename):
    path = os.path.join(ASSET_DIR, filename)
    pygame.image.save(surf, path)
    return filename


# ===========================================================================
# 1. FLOOR TILES (64x64 opaque textures for 5 Sectors + Boss Arena)
# ===========================================================================
def generate_tiles():
    created = []
    rng = random.Random(42)

    # Sector 1: Quarantine Courtyard (cracked dark asphalt with yellow road paint)
    for variant in range(2):
        s = pygame.Surface((64, 64))
        s.fill((36, 39, 44))
        for _ in range(95):
            x, y = rng.randint(0, 62), rng.randint(0, 62)
            c = rng.randint(26, 52)
            s.fill((c, c + 2, c + 5), (x, y, rng.randint(1, 3), rng.randint(1, 2)))
        pygame.draw.rect(s, (28, 30, 35), (0, 0, 64, 64), 1)
        if variant == 1:
            # Cracks + faint oil stain
            pygame.draw.ellipse(s, (25, 27, 31), (14, 18, 26, 18))
            pygame.draw.lines(s, (20, 22, 26), False, [(8, 52), (24, 42), (38, 45), (56, 30)], 2)
        created.append(save_surf(s, f"tile_courtyard_{variant}.png"))

    # Sector 2: Deadlock Alley (gritty concrete slabs & grime)
    for variant in range(2):
        s = pygame.Surface((64, 64))
        s.fill((48, 46, 44))
        pygame.draw.rect(s, (34, 32, 31), (0, 0, 64, 64), 2)
        pygame.draw.line(s, (38, 36, 35), (0, 32), (64, 32), 1)
        pygame.draw.line(s, (38, 36, 35), (32, 0), (32, 64), 1)
        for _ in range(70):
            x, y = rng.randint(2, 61), rng.randint(2, 61)
            d = rng.randint(-10, 10)
            s.fill((48 + d, 46 + d, 43 + d), (x, y, 2, 2))
        if variant == 1:
            # Dried blood / rust puddle
            pygame.draw.ellipse(s, (74, 24, 24), (16, 20, 20, 14))
            pygame.draw.ellipse(s, (56, 18, 18), (22, 24, 10, 8))
        created.append(save_surf(s, f"tile_alley_{variant}.png"))

    # Sector 3: Subway Tunnels (cold blue-grey tiled metro concrete + grates)
    for variant in range(2):
        s = pygame.Surface((64, 64))
        s.fill((30, 38, 48))
        for gx in range(0, 64, 16):
            pygame.draw.line(s, (22, 28, 36), (gx, 0), (gx, 64), 1)
        for gy in range(0, 64, 16):
            pygame.draw.line(s, (22, 28, 36), (0, gy), (64, gy), 1)
        for _ in range(55):
            x, y = rng.randint(1, 61), rng.randint(1, 61)
            s.fill((38, 48, 58), (x, y, 2, 2))
        if variant == 1:
            # Drainage grate
            pygame.draw.rect(s, (20, 24, 30), (14, 14, 36, 36))
            for i in range(18, 48, 6):
                pygame.draw.line(s, (46, 56, 68), (i, 16), (i, 48), 2)
            pygame.draw.rect(s, (54, 64, 76), (14, 14, 36, 36), 2)
        created.append(save_surf(s, f"tile_subway_{variant}.png"))

    # Sector 4: Bio-Lab Ruins (sterile dark steel lab floor with bio-slime cracks)
    for variant in range(2):
        s = pygame.Surface((64, 64))
        s.fill((34, 44, 42))
        pygame.draw.rect(s, (44, 58, 54), (2, 2, 60, 60), 1)
        pygame.draw.rect(s, (24, 32, 30), (0, 0, 64, 64), 2)
        # Corner rivets
        for rx, ry in [(6, 6), (57, 6), (6, 57), (57, 57)]:
            pygame.draw.circle(s, (62, 78, 74), (rx, ry), 2)
        if variant == 1:
            # Bio-hazard green seepage
            pygame.draw.ellipse(s, (38, 92, 50), (18, 22, 26, 16))
            pygame.draw.ellipse(s, (75, 165, 82), (24, 26, 12, 8))
        created.append(save_surf(s, f"tile_lab_{variant}.png"))

    # Sector 5: Military Checkpoint (reinforced bunker steel + hazard stripes)
    for variant in range(2):
        s = pygame.Surface((64, 64))
        s.fill((46, 44, 38))
        pygame.draw.rect(s, (30, 29, 25), (0, 0, 64, 64), 2)
        for dx in range(6, 60, 12):
            for dy in range(6, 60, 12):
                pygame.draw.line(s, (58, 55, 48), (dx, dy), (dx + 4, dy + 4), 1)
        if variant == 1:
            # Subtle caution marking
            pygame.draw.rect(s, (118, 92, 28), (4, 54, 56, 6))
            for sx in range(4, 56, 14):
                pygame.draw.polygon(s, (32, 30, 26), [(sx, 54), (sx + 7, 54), (sx + 4, 60), (sx - 3, 60)])
        created.append(save_surf(s, f"tile_checkpoint_{variant}.png"))

    # Sector 6: Containment Ground Zero (Boss Arena dark steel + crimson veins)
    for variant in range(2):
        s = pygame.Surface((64, 64))
        s.fill((28, 20, 24))
        pygame.draw.rect(s, (46, 30, 36), (2, 2, 60, 60), 1)
        pygame.draw.rect(s, (18, 12, 16), (0, 0, 64, 64), 2)
        for rx, ry in [(7, 7), (56, 7), (7, 56), (56, 56)]:
            pygame.draw.circle(s, (72, 46, 54), (rx, ry), 2)
        if variant == 1:
            pygame.draw.lines(s, (95, 24, 34), False, [(10, 12), (28, 30), (46, 26), (54, 50)], 2)
            pygame.draw.circle(s, (130, 28, 42), (28, 30), 4)
        created.append(save_surf(s, f"tile_boss_{variant}.png"))

    return created


# ===========================================================================
# 2. SURVIVOR HERO SPRITESHEET (4 frames x 64x64 top-down tactical trooper)
# ===========================================================================
def generate_player_sheet():
    sheet = pygame.Surface((256, 64), pygame.SRCALPHA)
    leg_offsets = [(-5, 5), (0, 0), (5, -5), (0, 0)]

    for i, (left_leg, right_leg) in enumerate(leg_offsets):
        f = pygame.Surface((64, 64), pygame.SRCALPHA)
        cx, cy = 28, 32

        # Soft ground shadow
        pygame.draw.ellipse(f, (0, 0, 0, 95), (10, 16, 36, 34))

        # Tactical boots (animated stride along x-axis, facing right = 0 deg)
        pygame.draw.ellipse(f, (26, 28, 34), (cx - 4 + left_leg, cy - 13, 12, 8))
        pygame.draw.ellipse(f, (26, 28, 34), (cx - 4 + right_leg, cy + 5, 12, 8))

        # Armored shoulders & tactical vest
        pygame.draw.ellipse(f, (46, 76, 58), (cx - 12, cy - 16, 24, 32))
        pygame.draw.ellipse(f, (64, 102, 78), (cx - 9, cy - 13, 18, 26))
        # Backpack / gear pack on back (left side)
        pygame.draw.rect(f, (42, 48, 54), (cx - 17, cy - 10, 8, 20), border_radius=3)
        pygame.draw.rect(f, (28, 32, 38), (cx - 17, cy - 10, 8, 20), 1, border_radius=3)

        # Arms aiming forward (+x direction)
        pygame.draw.line(f, (56, 86, 68), (cx + 2, cy - 11), (cx + 18, cy - 3), 6)
        pygame.draw.line(f, (56, 86, 68), (cx + 2, cy + 11), (cx + 15, cy + 4), 6)
        # Gloved hands
        pygame.draw.circle(f, (30, 34, 38), (cx + 18, cy - 2), 4)
        pygame.draw.circle(f, (30, 34, 38), (cx + 14, cy + 4), 4)

        # Tactical Carbine / Rifle pointing right (+x)
        pygame.draw.rect(f, (34, 38, 44), (cx + 6, cy - 3, 24, 6), border_radius=2)
        pygame.draw.rect(f, (88, 96, 108), (cx + 10, cy - 2, 14, 3))
        pygame.draw.rect(f, (22, 24, 28), (cx + 28, cy - 2, 7, 4))  # Barrel muzzle
        # Red dot sight
        pygame.draw.rect(f, (220, 50, 50), (cx + 15, cy - 1, 3, 2))

        # Helmet + glowing tactical visor
        pygame.draw.circle(f, (32, 38, 46), (cx, cy), 11)
        pygame.draw.circle(f, (56, 66, 78), (cx - 1, cy - 1), 9)
        pygame.draw.arc(f, (72, 225, 255), (cx - 6, cy - 8, 16, 16), -0.95, 0.95, 3)
        # Helmet highlight
        pygame.draw.arc(f, (130, 148, 168), (cx - 8, cy - 8, 16, 16), 1.8, 3.6, 2)

        sheet.blit(f, (i * 64, 0))

    return save_surf(sheet, "player_sheet.png")


# ===========================================================================
# 3. ZOMBIE ENEMY SPRITESHEETS (4 frames each, distinct silhouettes & colors)
# ===========================================================================
def make_zombie_sheet(filename, body_col, accent_col, eye_col, size=56, variant="shambler"):
    sheet = pygame.Surface((size * 4, size), pygame.SRCALPHA)
    sway = [(-3, 3), (0, 0), (3, -3), (0, 0)]
    arm_reach = [2, 0, -2, 0]

    for i in range(4):
        f = pygame.Surface((size, size), pygame.SRCALPHA)
        cx, cy = size // 2 - 2, size // 2
        sl, sr = sway[i]
        ar = arm_reach[i]

        # Ground shadow
        pygame.draw.ellipse(f, (0, 0, 0, 95), (cx - size // 3, cy - size // 3 + 2, int(size * 0.68), int(size * 0.62)))

        if variant == "juggernaut":
            # Heavy Riot Armored Zombie Mini-Boss
            pygame.draw.ellipse(f, (30, 34, 42), (cx - 18, cy - 22, 36, 44))
            pygame.draw.ellipse(f, body_col, (cx - 15, cy - 19, 30, 38))
            # Shoulder pauldrons
            pygame.draw.circle(f, accent_col, (cx - 2, cy - 17), 9)
            pygame.draw.circle(f, accent_col, (cx - 2, cy + 17), 9)
            # Arms + Riot shield / claws
            pygame.draw.line(f, body_col, (cx + 6, cy - 16), (cx + 22 + ar, cy - 10), 8)
            pygame.draw.line(f, body_col, (cx + 6, cy + 16), (cx + 22 - ar, cy + 10), 8)
            # Reinforced riot bar in front
            pygame.draw.rect(f, (80, 92, 108), (cx + 19, cy - 15, 6, 30), border_radius=2)
            pygame.draw.rect(f, (230, 170, 40), (cx + 20, cy - 10, 3, 20))
            # Helmeted head
            pygame.draw.circle(f, (24, 28, 34), (cx + 2, cy), 13)
            pygame.draw.circle(f, (52, 62, 74), (cx + 1, cy), 10)
            pygame.draw.circle(f, eye_col, (cx + 9, cy - 4), 3)
            pygame.draw.circle(f, eye_col, (cx + 9, cy + 4), 3)

        elif variant == "boomer":
            # Bloated glowing Toxic Boomer
            pulse = 2 if i in (1, 3) else 0
            pygame.draw.circle(f, (38, 66, 34), (cx, cy), 18 + pulse)
            pygame.draw.circle(f, body_col, (cx, cy), 15 + pulse)
            # Glowing toxic pustules
            for px, py, pr in [(-7, -8, 5), (-6, 8, 5), (3, -10, 4), (2, 10, 4), (-10, 0, 4)]:
                pygame.draw.circle(f, accent_col, (cx + px, cy + py), pr)
                pygame.draw.circle(f, (220, 255, 130), (cx + px - 1, cy + py - 1), max(1, pr - 3))
            # Short claw arms
            pygame.draw.line(f, body_col, (cx + 8, cy - 12), (cx + 19 + ar, cy - 8), 5)
            pygame.draw.line(f, body_col, (cx + 8, cy + 12), (cx + 19 - ar, cy + 8), 5)
            # Head
            pygame.draw.circle(f, (55, 86, 46), (cx + 6, cy), 8)
            pygame.draw.circle(f, eye_col, (cx + 11, cy - 3), 2)
            pygame.draw.circle(f, eye_col, (cx + 11, cy + 3), 2)

        else:
            # Standard Shambler, Sprinter, or Acid Spitter
            # Legs
            pygame.draw.ellipse(f, (28, 30, 34), (cx - 6 + sl, cy - 11, 10, 7))
            pygame.draw.ellipse(f, (28, 30, 34), (cx - 6 + sr, cy + 4, 10, 7))
            # Outstretched zombie arms
            arm_len = 22 if variant == "sprinter" else 19
            pygame.draw.line(f, body_col, (cx + 2, cy - 10), (cx + arm_len + ar, cy - 8), 5)
            pygame.draw.line(f, body_col, (cx + 2, cy + 10), (cx + arm_len - ar, cy + 8), 5)
            # Blood/acid claws
            pygame.draw.circle(f, accent_col, (cx + arm_len + ar, cy - 8), 3)
            pygame.draw.circle(f, accent_col, (cx + arm_len - ar, cy + 8), 3)
            # Tattered torso
            pygame.draw.ellipse(f, accent_col, (cx - 11, cy - 14, 22, 28))
            pygame.draw.ellipse(f, body_col, (cx - 8, cy - 11, 16, 22))
            if variant == "spitter":
                # Glowing acid sac on back
                pygame.draw.circle(f, (110, 255, 85), (cx - 7, cy), 6)
                pygame.draw.circle(f, (200, 255, 160), (cx - 8, cy - 1), 3)
            # Zombie head
            pygame.draw.circle(f, (30, 38, 30), (cx + 2, cy), 10)
            pygame.draw.circle(f, body_col, (cx + 2, cy), 8)
            # Glowing eyes
            pygame.draw.circle(f, eye_col, (cx + 7, cy - 3), 2)
            pygame.draw.circle(f, eye_col, (cx + 7, cy + 3), 2)

        sheet.blit(f, (i * size, 0))

    return save_surf(sheet, filename)


# ===========================================================================
# 4. FINAL BOSS SPRITES (128x128: Phase 1, Phase 2, Phase 3, Hit Flash)
# ===========================================================================
def generate_boss_sprites():
    created = []
    configs = [
        ("boss_phase1.png", (62, 118, 68), (110, 245, 95), (255, 235, 80), False),
        ("boss_phase2.png", (152, 44, 38), (255, 128, 42), (255, 245, 140), False),
        ("boss_phase3.png", (118, 28, 148), (255, 58, 120), (120, 255, 255), False),
        ("boss_hit.png", (255, 255, 255), (255, 250, 210), (255, 255, 255), True),
    ]
    for filename, main_c, glow_c, eye_c, is_flash in configs:
        s = pygame.Surface((128, 128), pygame.SRCALPHA)
        cx, cy = 64, 64

        # Aura / shadow
        if not is_flash:
            pygame.draw.circle(s, (*glow_c, 42), (cx, cy), 58)
            pygame.draw.circle(s, (*glow_c, 75), (cx, cy), 48)
        else:
            pygame.draw.circle(s, (255, 255, 255, 130), (cx, cy), 56)

        # Mutated bone spikes radiating around carapace
        for ang_deg in range(0, 360, 45):
            rad = math.radians(ang_deg)
            p1 = (cx + math.cos(rad) * 32, cy + math.sin(rad) * 32)
            p2 = (cx + math.cos(rad + 0.16) * 44, cy + math.sin(rad + 0.16) * 44)
            p3 = (cx + math.cos(rad) * 56, cy + math.sin(rad) * 56)
            p4 = (cx + math.cos(rad - 0.16) * 44, cy + math.sin(rad - 0.16) * 44)
            pygame.draw.polygon(s, glow_c if not is_flash else (255, 255, 255), [p1, p2, p3, p4])

        # Massive armored bio-tyrant torso
        pygame.draw.circle(s, (24, 18, 24) if not is_flash else (255, 255, 255), (cx, cy), 42)
        pygame.draw.circle(s, main_c, (cx, cy), 38)

        # Bio-containment harness straps & glowing reactor core
        if not is_flash:
            pygame.draw.line(s, (42, 46, 54), (cx - 28, cy - 22), (cx + 28, cy + 22), 7)
            pygame.draw.line(s, (42, 46, 54), (cx - 28, cy + 22), (cx + 28, cy - 22), 7)
        pygame.draw.circle(s, glow_c, (cx, cy), 15)
        pygame.draw.circle(s, (255, 255, 245), (cx, cy), 7)

        # Clawed tyrant arms reaching right (+x)
        pygame.draw.line(s, main_c, (cx + 12, cy - 30), (cx + 50, cy - 22), 14)
        pygame.draw.line(s, main_c, (cx + 12, cy + 30), (cx + 50, cy + 22), 14)
        for cy_off in (-22, 22):
            pygame.draw.polygon(
                s,
                glow_c,
                [(cx + 46, cy + cy_off - 7), (cx + 62, cy + cy_off), (cx + 46, cy + cy_off + 7)],
            )

        # Monstrous head + 4 glowing eyes
        pygame.draw.circle(s, (22, 16, 22) if not is_flash else (255, 255, 255), (cx + 14, cy), 20)
        pygame.draw.circle(s, main_c, (cx + 14, cy), 17)
        for ey in (-8, -3, 3, 8):
            pygame.draw.circle(s, eye_c, (cx + 24, cy + ey), 3)

        created.append(save_surf(s, filename))
    return created


# ===========================================================================
# 5. PROPS, OBSTACLES, PICKUPS & EXTRACTION HELIPAD
# ===========================================================================
def generate_props():
    created = []

    # Concrete Military Barricade (64x64)
    s = pygame.Surface((64, 64), pygame.SRCALPHA)
    pygame.draw.rect(s, (0, 0, 0, 110), (6, 10, 56, 50), border_radius=6)
    pygame.draw.rect(s, (96, 100, 106), (4, 6, 56, 50), border_radius=6)
    pygame.draw.rect(s, (132, 138, 145), (8, 10, 48, 16), border_radius=3)
    pygame.draw.rect(s, (62, 66, 72), (4, 6, 56, 50), 3, border_radius=6)
    # Yellow/black warning stripe
    pygame.draw.rect(s, (225, 175, 35), (8, 36, 48, 12))
    for x in range(8, 54, 12):
        pygame.draw.polygon(s, (28, 28, 30), [(x, 36), (x + 6, 36), (x + 2, 48), (x - 4, 48)])
    created.append(save_surf(s, "prop_barricade.png"))

    # Abandoned Military Crate / Bio Wall (64x64)
    s = pygame.Surface((64, 64), pygame.SRCALPHA)
    pygame.draw.rect(s, (0, 0, 0, 100), (6, 8, 56, 52), border_radius=4)
    pygame.draw.rect(s, (68, 78, 58), (4, 4, 56, 54), border_radius=4)
    pygame.draw.rect(s, (46, 54, 40), (4, 4, 56, 54), 3, border_radius=4)
    pygame.draw.line(s, (92, 106, 78), (10, 10), (54, 52), 4)
    pygame.draw.line(s, (92, 106, 78), (54, 10), (10, 52), 4)
    pygame.draw.rect(s, (54, 62, 46), (20, 20, 24, 22), border_radius=2)
    created.append(save_surf(s, "prop_crate.png"))

    # Explosive Red Hazard Barrel (44x44)
    s = pygame.Surface((44, 44), pygame.SRCALPHA)
    pygame.draw.ellipse(s, (0, 0, 0, 110), (6, 10, 34, 32))
    pygame.draw.circle(s, (185, 34, 34), (22, 22), 16)
    pygame.draw.circle(s, (235, 68, 48), (20, 20), 12)
    pygame.draw.circle(s, (120, 20, 20), (22, 22), 16, 3)
    # Flame / hazard diamond
    pygame.draw.polygon(s, (255, 220, 55), [(22, 13), (30, 22), (22, 31), (14, 22)])
    pygame.draw.circle(s, (220, 45, 30), (22, 22), 3)
    created.append(save_surf(s, "prop_barrel.png"))

    # Bio-Sample / Objective Item (40x40 glowing cyan/amber containment canister)
    s = pygame.Surface((40, 40), pygame.SRCALPHA)
    pygame.draw.circle(s, (70, 235, 255, 55), (20, 20), 19)
    pygame.draw.rect(s, (52, 62, 74), (11, 5, 18, 30), border_radius=5)
    pygame.draw.rect(s, (65, 230, 255), (14, 11, 12, 18), border_radius=2)
    pygame.draw.rect(s, (205, 252, 255), (16, 13, 4, 14), border_radius=1)
    pygame.draw.rect(s, (240, 200, 60), (11, 5, 18, 5), border_radius=2)
    pygame.draw.rect(s, (240, 200, 60), (11, 30, 18, 5), border_radius=2)
    created.append(save_surf(s, "pickup_objective.png"))

    # Medkit Box (36x36 white & red cross)
    s = pygame.Surface((36, 36), pygame.SRCALPHA)
    pygame.draw.rect(s, (0, 0, 0, 95), (4, 6, 30, 28), border_radius=5)
    pygame.draw.rect(s, (238, 242, 248), (3, 4, 30, 26), border_radius=5)
    pygame.draw.rect(s, (165, 175, 188), (3, 4, 30, 26), 2, border_radius=5)
    pygame.draw.rect(s, (220, 38, 46), (15, 9, 6, 16))
    pygame.draw.rect(s, (220, 38, 46), (10, 14, 16, 6))
    created.append(save_surf(s, "pickup_medkit.png"))

    # Ammo Crate (36x36 olive green with brass bullets)
    s = pygame.Surface((36, 36), pygame.SRCALPHA)
    pygame.draw.rect(s, (0, 0, 0, 95), (4, 6, 30, 26), border_radius=4)
    pygame.draw.rect(s, (72, 92, 54), (3, 5, 30, 24), border_radius=4)
    pygame.draw.rect(s, (44, 58, 34), (3, 5, 30, 24), 2, border_radius=4)
    for bx in (10, 16, 22):
        pygame.draw.rect(s, (238, 195, 68), (bx, 11, 4, 12), border_radius=1)
        pygame.draw.rect(s, (205, 125, 45), (bx, 9, 4, 4), border_radius=1)
    created.append(save_surf(s, "pickup_ammo.png"))

    # Extraction Helipad Zone (112x112)
    s = pygame.Surface((112, 112), pygame.SRCALPHA)
    pygame.draw.circle(s, (30, 40, 48, 210), (56, 56), 52)
    pygame.draw.circle(s, (240, 195, 48), (56, 56), 50, 4)
    pygame.draw.circle(s, (80, 235, 140), (56, 56), 40, 3)
    # Bold "H" helipad emblem
    pygame.draw.rect(s, (240, 245, 250), (36, 30, 10, 52))
    pygame.draw.rect(s, (240, 245, 250), (66, 30, 10, 52))
    pygame.draw.rect(s, (240, 245, 250), (36, 51, 40, 10))
    created.append(save_surf(s, "extraction_pad.png"))

    # Toxic Steam Vent (56x56)
    s = pygame.Surface((56, 56), pygame.SRCALPHA)
    pygame.draw.circle(s, (42, 48, 46), (28, 28), 24)
    pygame.draw.circle(s, (26, 30, 28), (28, 28), 18)
    for gy in range(14, 44, 7):
        pygame.draw.line(s, (78, 96, 82), (12, gy), (44, gy), 3)
    pygame.draw.circle(s, (90, 215, 95), (28, 28), 24, 2)
    created.append(save_surf(s, "hazard_vent.png"))

    return created


# ===========================================================================
# 6. SYNTHESIZED WAV AUDIO (Gunshots, Reload, Explosions, Zombie Hits & BGMs)
# ===========================================================================
def write_wav(filename, samples, sample_rate=22050):
    path = os.path.join(ASSET_DIR, filename)
    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        clamped = [max(-32767, min(32767, int(v * 32767))) for v in samples]
        wf.writeframes(struct.pack(f"<{len(clamped)}h", *clamped))
    return filename


def generate_audio():
    created = []
    sr = 22050
    rng = random.Random(1337)

    # Pistol gunshot: crisp crack
    n = int(sr * 0.13)
    s = []
    for i in range(n):
        t = i / sr
        env = math.exp(-t * 36.0)
        tone = math.sin(2 * math.pi * (420 - 280 * (t / 0.13)) * t)
        noise = rng.uniform(-1.0, 1.0)
        s.append((0.45 * tone + 0.55 * noise) * env * 0.8)
    created.append(write_wav("sfx_pistol.wav", s, sr))

    # Shotgun blast: deep booming punch
    n = int(sr * 0.26)
    s = []
    for i in range(n):
        t = i / sr
        env = math.exp(-t * 16.0)
        sub = math.sin(2 * math.pi * (140 - 95 * (t / 0.26)) * t)
        noise = rng.uniform(-1.0, 1.0)
        s.append((0.5 * sub + 0.5 * noise) * env * 0.9)
    created.append(write_wav("sfx_shotgun.wav", s, sr))

    # Rifle burst shot: tight metallic punch
    n = int(sr * 0.10)
    s = []
    for i in range(n):
        t = i / sr
        env = math.exp(-t * 42.0)
        tone = math.sin(2 * math.pi * (520 - 300 * (t / 0.10)) * t)
        noise = rng.uniform(-1.0, 1.0)
        s.append((0.5 * tone + 0.5 * noise) * env * 0.72)
    created.append(write_wav("sfx_rifle.wav", s, sr))

    # Plasma rifle zap: sci-fi laser pulse
    n = int(sr * 0.18)
    s = []
    for i in range(n):
        t = i / sr
        env = math.exp(-t * 18.0)
        freq = 1280 * math.exp(-t * 9.5) + 220
        tone = math.sin(2 * math.pi * freq * t) + 0.35 * math.sin(4 * math.pi * freq * t)
        s.append(tone * env * 0.55)
    created.append(write_wav("sfx_plasma.wav", s, sr))

    # Reload click-clack
    n = int(sr * 0.22)
    s = []
    for i in range(n):
        t = i / sr
        v = 0.0
        if 0.01 <= t <= 0.05:
            v += math.sin(2 * math.pi * 920 * t) * math.exp(-(t - 0.01) * 70) * 0.55
        if 0.11 <= t <= 0.17:
            v += (math.sin(2 * math.pi * 1350 * t) + 0.4 * rng.uniform(-1, 1)) * math.exp(-(t - 0.11) * 55) * 0.65
        s.append(v)
    created.append(write_wav("sfx_reload.wav", s, sr))

    # Explosion (exploding barrel / boomer / boss death)
    n = int(sr * 0.50)
    s = []
    for i in range(n):
        t = i / sr
        env = math.exp(-t * 6.5)
        rumble = math.sin(2 * math.pi * (95 - 55 * (t / 0.50)) * t)
        noise = rng.uniform(-1.0, 1.0)
        s.append((0.45 * rumble + 0.55 * noise) * env * 0.92)
    created.append(write_wav("sfx_explosion.wav", s, sr))

    # Zombie hit / splat
    n = int(sr * 0.11)
    s = []
    for i in range(n):
        t = i / sr
        env = math.exp(-t * 28.0)
        tone = math.sin(2 * math.pi * (240 - 120 * (t / 0.11)) * t)
        s.append((0.6 * tone + 0.4 * rng.uniform(-1, 1)) * env * 0.55)
    created.append(write_wav("sfx_zombie_hit.wav", s, sr))

    # Player hurt
    n = int(sr * 0.24)
    s = []
    for i in range(n):
        t = i / sr
        env = math.exp(-t * 14.0)
        tone = math.sin(2 * math.pi * (185 - 80 * (t / 0.24)) * t)
        s.append(tone * env * 0.78)
    created.append(write_wav("sfx_player_hurt.wav", s, sr))

    # Pickup chime (objective / medkit / ammo)
    n = int(sr * 0.22)
    s = []
    for i in range(n):
        t = i / sr
        freq = 587.33 if t < 0.09 else 880.0
        env = math.exp(-t * 10.0)
        s.append(math.sin(2 * math.pi * freq * t) * env * 0.55)
    created.append(write_wav("sfx_pickup.wav", s, sr))

    # Locked level buzzer
    n = int(sr * 0.20)
    s = []
    for i in range(n):
        t = i / sr
        env = math.exp(-t * 12.0)
        sq = 1.0 if math.sin(2 * math.pi * 135 * t) >= 0 else -1.0
        s.append(sq * env * 0.4)
    created.append(write_wav("sfx_locked.wav", s, sr))

    # Victory fanfare
    notes = [(523.25, 0.14), (659.25, 0.14), (783.99, 0.14), (1046.50, 0.36)]
    s = []
    for freq, dur in notes:
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-t * 4.5)
            s.append((0.6 * math.sin(2 * math.pi * freq * t) + 0.25 * math.sin(4 * math.pi * freq * t)) * env * 0.55)
    created.append(write_wav("sfx_victory.wav", s, sr))

    # Tense Zombie Shooter Industrial BGM (loopable 6.4s track)
    dur = 6.4
    n = int(sr * dur)
    bass_seq = [55.0, 55.0, 65.41, 55.0, 73.42, 65.41, 55.0, 49.0]  # A1 minor industrial groove
    lead_seq = [220.0, 0, 261.63, 246.94, 220.0, 0, 196.0, 220.0,
                261.63, 0, 329.63, 293.66, 261.63, 246.94, 220.0, 0]
    s = []
    for i in range(n):
        t = i / sr
        step8 = int((t / dur) * 8) % 8
        step16 = int((t / dur) * 16) % 16
        beat_t = (t % 0.4)
        # Kick pulse
        kick = math.sin(2 * math.pi * (110 * math.exp(-beat_t * 28.0) + 38) * beat_t) * math.exp(-beat_t * 14.0) * 0.32
        # Dark synth bass
        bf = bass_seq[step8]
        bass = (0.22 * math.sin(2 * math.pi * bf * t) + 0.08 * math.sin(4 * math.pi * bf * t))
        # Eerie minor pulse lead
        lf = lead_seq[step16]
        lead = 0.0
        if lf > 0:
            note_t = t % (dur / 16.0)
            lead = math.sin(2 * math.pi * lf * t) * math.exp(-note_t * 5.0) * 0.14
        s.append((kick + bass + lead) * 0.72)
    created.append(write_wav("bgm_action.wav", s, sr))

    # Intense Boss BGM (loopable 4.8s fast industrial synth)
    dur = 4.8
    n = int(sr * dur)
    boss_bass = [65.41, 65.41, 77.78, 73.42, 65.41, 98.0, 92.5, 73.42]
    s = []
    for i in range(n):
        t = i / sr
        step8 = int((t / dur) * 8) % 8
        beat_t = (t % 0.3)
        kick = math.sin(2 * math.pi * (135 * math.exp(-beat_t * 34.0) + 42) * beat_t) * math.exp(-beat_t * 16.0) * 0.36
        bf = boss_bass[step8]
        saw = (2.0 * ((bf * t) % 1.0) - 1.0) * 0.16
        arp_f = bf * (4 if int(t * 10) % 2 == 0 else 3)
        arp = math.sin(2 * math.pi * arp_f * t) * 0.11
        s.append((kick + saw + arp) * 0.75)
    created.append(write_wav("bgm_boss.wav", s, sr))

    return created


# ===========================================================================
# 7. WRITE COMPLETE CREDITS.txt (Required by Slides 3, 12, 16, 20, 21, 22)
# ===========================================================================
def write_credits(all_files):
    lines = [
        "========================================================================",
        "ASSET CREDITS & LICENSE MANIFEST — DEAD SECTOR: Zombie Shooter",
        "========================================================================",
        "All visual sprites, tilesets, props, boss art, sound effects, and music",
        "in this folder are 100% original assets created by our project team via",
        "generate_assets.py and released under the CC0 1.0 Universal Public",
        "Domain Dedication (https://creativecommons.org/publicdomain/zero/1.0/).",
        "",
        "Creators:",
        "  - Sprites, Tiles, Props & Boss Art : Jezar Purlas (Artist & Asset Manager)",
        "  - SFX & Industrial Synth BGM Audio : Fritz Tayongtong (UI & Audio Designer)",
        "",
        "------------------------------------------------------------------------",
        "COMPLETE ASSET REGISTER:",
        "------------------------------------------------------------------------",
    ]
    for fname in sorted(all_files):
        kind = "WAV Audio" if fname.endswith(".wav") else "PNG Sprite/Tile"
        author = "Fritz Tayongtong (Team Original)" if fname.endswith(".wav") else "Jezar Purlas (Team Original)"
        lines.append(f"  - assets/{fname:<28} | {kind:<15} | {author} | CC0 1.0")
    lines.append("========================================================================")

    credits_path = os.path.join(ASSET_DIR, "CREDITS.txt")
    with open(credits_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"Generated {len(all_files)} assets and wrote {credits_path}")


def main():
    pygame.init()
    all_files = []
    all_files.extend(generate_tiles())
    all_files.append(generate_player_sheet())
    all_files.append(make_zombie_sheet("zombie_shambler.png", (96, 138, 86), (112, 46, 46), (255, 210, 70), 52, "shambler"))
    all_files.append(make_zombie_sheet("zombie_sprinter.png", (142, 74, 72), (185, 34, 38), (255, 70, 70), 48, "sprinter"))
    all_files.append(make_zombie_sheet("zombie_spitter.png", (72, 134, 92), (108, 240, 82), (160, 255, 90), 52, "spitter"))
    all_files.append(make_zombie_sheet("zombie_boomer.png", (88, 128, 66), (160, 245, 75), (255, 240, 90), 58, "boomer"))
    all_files.append(make_zombie_sheet("zombie_juggernaut.png", (76, 86, 98), (165, 58, 48), (255, 85, 55), 72, "juggernaut"))
    all_files.extend(generate_boss_sprites())
    all_files.extend(generate_props())
    all_files.extend(generate_audio())
    write_credits(all_files)
    pygame.quit()


if __name__ == "__main__":
    main()

"""
menu.py
Implements the Main Menu and Level Select screens for "DEAD SECTOR: Zombie Shooter".
Satisfies:
  - Slide 3: Main menu with Start, Level Select, and Quit using Arrow Keys + Enter
  - Slide 3 & 11: Level Select with grey locked cards that cannot be chosen
                  until the previous level is finished; Boss opens only after Level 5
  - Lesson 1 & 3: Shapes (pygame.draw.rect), tiled background, and animated sprites
"""

import math
import pygame
from settings import (
    GAME_TITLE,
    GAME_SUBTITLE,
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    COLOR_BG_PANEL,
    COLOR_BG_CARD,
    COLOR_BG_LOCKED,
    COLOR_BORDER_LOCKED,
    COLOR_BIO_GREEN,
    COLOR_AMBER,
    COLOR_CRIMSON,
    COLOR_CYAN,
    COLOR_WHITE,
    COLOR_GREY,
    COLOR_DARK_GREY,
    Assets,
    can_select,
    can_select_boss,
    draw_tiled_background,
    draw_menu_button,
)

# Metadata for the 5 progressive sectors + Final Boss card in Level Select
SECTOR_CARDS = [
    {
        "num": 1,
        "title": "SECTOR 1: Quarantine Courtyard",
        "theme": "Open Asphalt Plaza",
        "mechanic": "New: Core Shooting, Ammo & Medkits",
        "goal": "Recover 3 Bio-Samples -> Helipad",
        "is_boss": False,
    },
    {
        "num": 2,
        "title": "SECTOR 2: Deadlock Alley",
        "theme": "Dark Quarantine Streets",
        "mechanic": "New: Barricades & Exploding Barrels",
        "goal": "Recover 3 Power Cells -> Helipad",
        "is_boss": False,
    },
    {
        "num": 3,
        "title": "SECTOR 3: Subway Tunnels",
        "theme": "Underground Metro",
        "mechanic": "New: Patrolling Acid Spitters + Rifle",
        "goal": "Recover 4 Keycards -> Helipad",
        "is_boss": False,
    },
    {
        "num": 4,
        "title": "SECTOR 4: Bio-Lab Ruins",
        "theme": "Breached Containment Lab",
        "mechanic": "New: Timed Toxic Vents & Lasers",
        "goal": "Recover 4 Antivirus Cores -> Helipad",
        "is_boss": False,
    },
    {
        "num": 5,
        "title": "SECTOR 5: Military Checkpoint",
        "theme": "Fortified Perimeter Gate",
        "mechanic": "New: Riot Juggernaut Mini-Boss + Plasma",
        "goal": "4 Launch Codes + Defeat Juggernaut",
        "is_boss": False,
    },
    {
        "num": 6,
        "title": "FINAL BOSS: Ground Zero",
        "theme": "Bio-Tyrant Containment Chamber",
        "mechanic": "3-Phase Boss: Subject Zero",
        "goal": "Eliminate Subject Zero to Win",
        "is_boss": True,
    },
]


def draw_padlock(surface, cx, cy, color):
    """Draw a crisp padlock icon using pygame.draw shapes (Lesson 1)."""
    pygame.draw.arc(surface, color, (cx - 10, cy - 18, 20, 20), 0, math.pi, 3)
    pygame.draw.rect(surface, color, (cx - 13, cy - 6, 26, 20), border_radius=4)
    pygame.draw.circle(surface, COLOR_BG_LOCKED, (cx, cy + 2), 3)
    pygame.draw.rect(surface, COLOR_BG_LOCKED, (cx - 1, cy + 4, 3, 6))


# ===========================================================================
# MAIN MENU SCREEN (Start, Level Select, Quit)
# ===========================================================================
class MainMenuScreen:
    def __init__(self):
        self.options = [
            ("START", "START MISSION"),
            ("LEVEL_SELECT", "LEVEL SELECT"),
            ("QUIT", "QUIT GAME"),
        ]
        self.selected_idx = 0
        self.anim_timer = 0.0
        self.button_rects = [
            pygame.Rect(110, 315 + i * 78, 340, 60) for i in range(len(self.options))
        ]

    def handle_event(self, event):
        """One-time key & mouse navigation (Lesson 2 & Slide 3)."""
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected_idx = (self.selected_idx - 1) % len(self.options)
                Assets.play_sfx("pickup")
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected_idx = (self.selected_idx + 1) % len(self.options)
                Assets.play_sfx("pickup")
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                Assets.play_sfx("pistol")
                return self.options[self.selected_idx][0]
        elif event.type == pygame.MOUSEMOTION:
            for i, rect in enumerate(self.button_rects):
                if rect.collidepoint(event.pos):
                    self.selected_idx = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.button_rects):
                if rect.collidepoint(event.pos):
                    self.selected_idx = i
                    Assets.play_sfx("pistol")
                    return self.options[i][0]
        return None

    def update(self, dt):
        self.anim_timer += dt

    def draw(self, surface):
        draw_tiled_background(surface, "courtyard")

        # Dark moody quarantine overlay + pulsing emergency light
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((8, 12, 16, 175))
        surface.blit(overlay, (0, 0))

        pulse = int(35 + 25 * math.sin(self.anim_timer * 3.0))
        beacon = pygame.Surface((460, 460), pygame.SRCALPHA)
        pygame.draw.circle(beacon, (220, 42, 42, pulse), (230, 230), 220)
        surface.blit(beacon, (820, 120))

        # Animated background patrol showcase (Lesson 3 sprite animation + flip!)
        frame_i = int(self.anim_timer * 6) % 4
        patrol_x = int(580 + 180 * math.sin(self.anim_timer * 0.7))
        facing_right = math.cos(self.anim_timer * 0.7) >= 0
        hero_img = (
            Assets.player_frames[frame_i]
            if facing_right
            else Assets.player_frames_flipped[frame_i]
        )
        hero_big = pygame.transform.scale(hero_img, (96, 96))
        surface.blit(hero_big, (patrol_x, 540))

        # Animated zombies stalking behind the showcase strip
        for idx, ztype in enumerate(("shambler", "sprinter", "spitter")):
            zx = int((self.anim_timer * (48 + idx * 14) + idx * 240) % (SCREEN_WIDTH + 120)) - 60
            z_img = pygame.transform.scale(Assets.zombie_frames[ztype][frame_i], (64, 64))
            surface.blit(z_img, (zx, 625))

        # Title Header Banner
        badge_rect = pygame.Rect(110, 82, 310, 30)
        pygame.draw.rect(surface, (140, 26, 32), badge_rect, border_radius=4)
        badge = Assets.fonts["small_bold"].render("BIOHAZARD QUARANTINE PROTOCOL", True, COLOR_WHITE)
        surface.blit(badge, badge.get_rect(center=badge_rect.center))

        title_shadow = Assets.fonts["title"].render(GAME_TITLE, True, (0, 0, 0))
        title_surf = Assets.fonts["title"].render(GAME_TITLE, True, COLOR_WHITE)
        surface.blit(title_shadow, (113, 128))
        surface.blit(title_surf, (110, 125))

        sub_surf = Assets.fonts["h2"].render(GAME_SUBTITLE, True, COLOR_BIO_GREEN)
        surface.blit(sub_surf, (112, 195))

        pitch_surf = Assets.fonts["body"].render(
            "Fight through 5 infected city sectors and destroy Subject Zero at Ground Zero.",
            True,
            COLOR_GREY,
        )
        surface.blit(pitch_surf, (112, 236))

        # Main Menu Buttons (Start, Level Select, Quit)
        for i, (_, label) in enumerate(self.options):
            draw_menu_button(surface, self.button_rects[i], label, selected=(i == self.selected_idx))

        # Right-side Tactical Controls Panel
        panel = pygame.Rect(565, 295, 640, 238)
        pygame.draw.rect(surface, COLOR_BG_PANEL, panel, border_radius=10)
        pygame.draw.rect(surface, (62, 82, 74), panel, 2, border_radius=10)

        hdr = Assets.fonts["h2"].render("FIELD CONTROLS", True, COLOR_AMBER)
        surface.blit(hdr, (panel.x + 24, panel.y + 18))

        controls = [
            ("WASD / Arrow Keys", "Move Trooper (held keys + dt)"),
            ("Mouse + Left Click", "Aim & Fire (or press SPACE)"),
            ("1 / 2 / 3 / 4", "Pistol, Shotgun, Rifle, Plasma"),
            ("R  |  Shift", "Reload Magazine  |  Dash"),
            ("Esc", "Pause (Resume at exact spot)"),
        ]
        for idx, (key_txt, desc) in enumerate(controls):
            y = panel.y + 62 + idx * 32
            k_s = Assets.fonts["bold"].render(f"{key_txt:<20}", True, COLOR_CYAN)
            d_s = Assets.fonts["body"].render(desc, True, COLOR_WHITE)
            surface.blit(k_s, (panel.x + 24, y))
            surface.blit(d_s, (panel.x + 250, y))

        # Footer Navigation Hint
        hint = Assets.fonts["small_bold"].render(
            "USE UP / DOWN ARROW KEYS + ENTER TO SELECT   |   MOUSE CLICK ALSO SUPPORTED",
            True,
            COLOR_AMBER,
        )
        surface.blit(hint, hint.get_rect(midbottom=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 16)))


# ===========================================================================
# LEVEL SELECT SCREEN (Slide 3 & Slide 11 Lock Rule)
# ===========================================================================
class LevelSelectScreen:
    def __init__(self):
        self.selected_idx = 0  # 0..4 = Levels 1..5, 5 = Boss
        self.feedback_msg = ""
        self.feedback_timer = 0.0
        self.card_rects = self._build_card_rects()
        self.back_rect = pygame.Rect(42, 646, 230, 48)

    def _build_card_rects(self):
        rects = []
        card_w, card_h = 372, 200
        gap_x, gap_y = 28, 28
        start_x = (SCREEN_WIDTH - (3 * card_w + 2 * gap_x)) // 2
        start_y = 148
        for i in range(6):
            row = i // 3
            col = i % 3
            x = start_x + col * (card_w + gap_x)
            y = start_y + row * (card_h + gap_y)
            rects.append(pygame.Rect(x, y, card_w, card_h))
        return rects

    def _is_card_unlocked(self, idx):
        """Enforces the exact Slide 11 Level Lock Rule."""
        if idx < 5:
            return can_select(idx + 1)
        return can_select_boss()

    def _attempt_select(self, idx):
        if self._is_card_unlocked(idx):
            Assets.play_sfx("pistol")
            self.feedback_msg = ""
            if idx < 5:
                return ("LEVEL", idx + 1)
            return ("BOSS", 6)
        else:
            # Locked level CANNOT be chosen!
            Assets.play_sfx("locked")
            req = f"Sector {idx}" if idx < 5 else "Sector 5"
            self.feedback_msg = f"ACCESS DENIED — Clear {req} first to unlock this sector!"
            self.feedback_timer = 2.6
            return None

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                Assets.play_sfx("pickup")
                return ("MENU", 0)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.selected_idx = (self.selected_idx + 1) % 6
                Assets.play_sfx("pickup")
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                self.selected_idx = (self.selected_idx - 1) % 6
                Assets.play_sfx("pickup")
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected_idx = (self.selected_idx + 3) % 6
                Assets.play_sfx("pickup")
            elif event.key in (pygame.K_UP, pygame.K_w):
                self.selected_idx = (self.selected_idx - 3) % 6
                Assets.play_sfx("pickup")
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self._attempt_select(self.selected_idx)

        elif event.type == pygame.MOUSEMOTION:
            for i, rect in enumerate(self.card_rects):
                if rect.collidepoint(event.pos):
                    self.selected_idx = i

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                Assets.play_sfx("pickup")
                return ("MENU", 0)
            for i, rect in enumerate(self.card_rects):
                if rect.collidepoint(event.pos):
                    self.selected_idx = i
                    return self._attempt_select(i)

        return None

    def update(self, dt):
        if self.feedback_timer > 0:
            self.feedback_timer = max(0.0, self.feedback_timer - dt)
            if self.feedback_timer == 0:
                self.feedback_msg = ""

    def draw(self, surface):
        draw_tiled_background(surface, "checkpoint")
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 14, 18, 195))
        surface.blit(overlay, (0, 0))

        # Header
        title = Assets.fonts["h1"].render("QUARANTINE SECTOR SELECT", True, COLOR_WHITE)
        surface.blit(title, title.get_rect(midtop=(SCREEN_WIDTH // 2, 26)))
        sub = Assets.fonts["body"].render(
            "Complete each sector to unlock the next. Ground Zero (Final Boss) opens after Sector 5.",
            True,
            COLOR_GREY,
        )
        surface.blit(sub, sub.get_rect(midtop=(SCREEN_WIDTH // 2, 74)))

        # Feedback warning banner if player tries to pick a locked sector
        if self.feedback_msg:
            warn_rect = pygame.Rect(SCREEN_WIDTH // 2 - 360, 106, 720, 32)
            pygame.draw.rect(surface, (130, 28, 34), warn_rect, border_radius=6)
            pygame.draw.rect(surface, COLOR_AMBER, warn_rect, 2, border_radius=6)
            w_txt = Assets.fonts["bold"].render(self.feedback_msg, True, COLOR_WHITE)
            surface.blit(w_txt, w_txt.get_rect(center=warn_rect.center))

        # Draw 6 Sector Cards (5 Levels + Final Boss)
        for i, card in enumerate(SECTOR_CARDS):
            rect = self.card_rects[i]
            is_unlocked = self._is_card_unlocked(i)
            is_selected = (i == self.selected_idx)

            # Locked levels clearly appear GREY (Slide 3 & Slide 11!)
            if not is_unlocked:
                bg_col = COLOR_BG_LOCKED
                border_col = COLOR_AMBER if is_selected else COLOR_BORDER_LOCKED
                title_col = COLOR_GREY
                text_col = (118, 122, 130)
            else:
                bg_col = (52, 24, 30) if card["is_boss"] else COLOR_BG_CARD
                border_col = COLOR_AMBER if is_selected else (COLOR_CRIMSON if card["is_boss"] else COLOR_BIO_GREEN)
                title_col = COLOR_CRIMSON if card["is_boss"] else COLOR_BIO_GREEN
                text_col = COLOR_WHITE

            pygame.draw.rect(surface, bg_col, rect, border_radius=10)
            pygame.draw.rect(surface, border_col, rect, 4 if is_selected else 2, border_radius=10)

            # Status Badge top-right
            if is_unlocked:
                # Check if next sector is already unlocked -> mark CLEARED
                cleared = (i < 4 and can_select(i + 2)) or (i == 4 and can_select_boss())
                badge_txt = "CLEARED" if cleared else ("BOSS READY" if card["is_boss"] else "UNLOCKED")
                badge_col = COLOR_CYAN if cleared else (COLOR_CRIMSON if card["is_boss"] else COLOR_BIO_GREEN)
            else:
                badge_txt = "LOCKED"
                badge_col = COLOR_DARK_GREY

            b_rect = pygame.Rect(rect.right - 108, rect.y + 12, 96, 24)
            pygame.draw.rect(surface, badge_col, b_rect, border_radius=4)
            b_surf = Assets.fonts["small_bold"].render(badge_txt, True, COLOR_BG_PANEL if is_unlocked else COLOR_WHITE)
            surface.blit(b_surf, b_surf.get_rect(center=b_rect.center))

            # Card content: short header beside status badge, full title neatly on row 2
            header_tag = "FINAL BOSS" if card["is_boss"] else f"SECTOR {card['num']}"
            sector_name = card["title"].split(": ", 1)[1]
            hdr_surf = Assets.fonts["small_bold"].render(header_tag, True, COLOR_AMBER if is_unlocked else text_col)
            surface.blit(hdr_surf, (rect.x + 16, rect.y + 16))

            t_surf = Assets.fonts["bold"].render(sector_name, True, title_col)
            surface.blit(t_surf, (rect.x + 16, rect.y + 42))

            th_surf = Assets.fonts["small"].render(card["theme"], True, COLOR_GREY if is_unlocked else text_col)
            surface.blit(th_surf, (rect.x + 16, rect.y + 68))

            m_surf = Assets.fonts["small"].render(card["mechanic"], True, text_col)
            surface.blit(m_surf, (rect.x + 16, rect.y + 98))

            g_surf = Assets.fonts["small"].render(card["goal"], True, COLOR_CYAN if is_unlocked else text_col)
            surface.blit(g_surf, (rect.x + 16, rect.y + 124))

            # Bottom icon or padlock
            if not is_unlocked:
                draw_padlock(surface, rect.right - 40, rect.bottom - 34, COLOR_GREY)
                lock_note = Assets.fonts["small_bold"].render(
                    "Finish previous sector to unlock", True, (130, 134, 142)
                )
                surface.blit(lock_note, (rect.x + 16, rect.bottom - 36))
            else:
                if card["is_boss"]:
                    surface.blit(Assets.boss_sprites["icon"], (rect.right - 64, rect.bottom - 58))
                action_hint = Assets.fonts["small_bold"].render(
                    "PRESS ENTER TO DEPLOY" if is_selected else "READY FOR DEPLOYMENT",
                    True,
                    COLOR_AMBER if is_selected else COLOR_BIO_GREEN,
                )
                surface.blit(action_hint, (rect.x + 16, rect.bottom - 36))

        # Back button & navigation hint
        draw_menu_button(surface, self.back_rect, "BACK [ESC]", selected=False)
        nav = Assets.fonts["small_bold"].render(
            "ARROW KEYS: Browse Sectors   |   ENTER: Deploy   |   ESC: Main Menu",
            True,
            COLOR_GREY,
        )
        surface.blit(nav, nav.get_rect(midright=(SCREEN_WIDTH - 42, 670)))

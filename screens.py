"""
screens.py
Implements Pause, Game Over, and Victory screens for "DEAD SECTOR: Zombie Shooter".
Satisfies Slides 3, 10, 12, 15, and 20:
  - Pause (Esc): freezes level/boss and Resume returns to exact spot
  - Game Over: appears when all lives reach 0, with Retry and Main Menu options
  - Victory: appears after defeating Subject Zero, displays Team/Asset Credits,
             and returns to Main Menu so players can replay any unlocked level
"""

import pygame
from settings import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    COLOR_BG_PANEL,
    COLOR_BIO_GREEN,
    COLOR_AMBER,
    COLOR_CRIMSON,
    COLOR_CYAN,
    COLOR_WHITE,
    COLOR_GREY,
    TEAM_MEMBERS,
    Assets,
    draw_tiled_background,
    draw_menu_button,
)


# ===========================================================================
# PAUSE OVERLAY (Esc -> Resume returns to exact spot!)
# ===========================================================================
class PauseOverlay:
    def __init__(self):
        self.options = [
            ("RESUME", "RESUME MISSION"),
            ("RESTART", "RESTART SECTOR"),
            ("MENU", "MAIN MENU"),
        ]
        self.selected_idx = 0
        self.rects = [
            pygame.Rect(SCREEN_WIDTH // 2 - 165, 290 + i * 74, 330, 56)
            for i in range(len(self.options))
        ]

    def reset(self):
        self.selected_idx = 0

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return "RESUME"
            elif event.key in (pygame.K_UP, pygame.K_w):
                self.selected_idx = (self.selected_idx - 1) % len(self.options)
                Assets.play_sfx("pickup")
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected_idx = (self.selected_idx + 1) % len(self.options)
                Assets.play_sfx("pickup")
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                Assets.play_sfx("pistol")
                return self.options[self.selected_idx][0]
        elif event.type == pygame.MOUSEMOTION:
            for i, r in enumerate(self.rects):
                if r.collidepoint(event.pos):
                    self.selected_idx = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, r in enumerate(self.rects):
                if r.collidepoint(event.pos):
                    self.selected_idx = i
                    Assets.play_sfx("pistol")
                    return self.options[i][0]
        return None

    def draw(self, surface):
        # Semi-transparent dim over the exact frozen gameplay frame
        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((6, 9, 13, 185))
        surface.blit(dim, (0, 0))

        box = pygame.Rect(SCREEN_WIDTH // 2 - 230, 170, 460, 385)
        pygame.draw.rect(surface, COLOR_BG_PANEL, box, border_radius=12)
        pygame.draw.rect(surface, COLOR_AMBER, box, 3, border_radius=12)

        title = Assets.fonts["h1"].render("MISSION PAUSED", True, COLOR_AMBER)
        surface.blit(title, title.get_rect(midtop=(SCREEN_WIDTH // 2, 198)))
        sub = Assets.fonts["small"].render("Press ESC or select Resume to return to your exact position.", True, COLOR_GREY)
        surface.blit(sub, sub.get_rect(midtop=(SCREEN_WIDTH // 2, 248)))

        for i, (_, label) in enumerate(self.options):
            draw_menu_button(surface, self.rects[i], label, selected=(i == self.selected_idx))


# ===========================================================================
# GAME OVER SCREEN (Retry / Main Menu)
# ===========================================================================
class GameOverScreen:
    def __init__(self):
        self.options = [
            ("RETRY", "RETRY SECTOR"),
            ("LEVEL_SELECT", "LEVEL SELECT"),
            ("MENU", "MAIN MENU"),
        ]
        self.selected_idx = 0
        self.rects = [
            pygame.Rect(SCREEN_WIDTH // 2 - 170, 390 + i * 74, 340, 58)
            for i in range(len(self.options))
        ]

    def reset(self):
        self.selected_idx = 0

    def handle_event(self, event):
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
            for i, r in enumerate(self.rects):
                if r.collidepoint(event.pos):
                    self.selected_idx = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, r in enumerate(self.rects):
                if r.collidepoint(event.pos):
                    self.selected_idx = i
                    Assets.play_sfx("pistol")
                    return self.options[i][0]
        return None

    def draw(self, surface, stats):
        draw_tiled_background(surface, "alley")
        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((22, 6, 8, 210))
        surface.blit(dim, (0, 0))

        title = Assets.fonts["title"].render("SQUAD OVERRUN — GAME OVER", True, COLOR_CRIMSON)
        surface.blit(title, title.get_rect(midtop=(SCREEN_WIDTH // 2, 110)))

        sub = Assets.fonts["h2"].render(f"Fallen in {stats.last_sector_name}  (All unlocked sectors kept!)", True, COLOR_WHITE)
        surface.blit(sub, sub.get_rect(midtop=(SCREEN_WIDTH // 2, 185)))

        # Combat stats card
        card = pygame.Rect(SCREEN_WIDTH // 2 - 280, 240, 560, 112)
        pygame.draw.rect(surface, COLOR_BG_PANEL, card, border_radius=10)
        pygame.draw.rect(surface, COLOR_CRIMSON, card, 2, border_radius=10)

        stat_line1 = Assets.fonts["h2"].render(
            f"ZOMBIES ELIMINATED: {stats.total_kills}   |   SCORE: {stats.total_score}",
            True,
            COLOR_AMBER,
        )
        stat_line2 = Assets.fonts["body"].render(
            f"SHOT ACCURACY: {stats.accuracy_pct()}%   |   TIP: Use [SHIFT] Dash & Exploding Barrels!",
            True,
            COLOR_GREY,
        )
        surface.blit(stat_line1, stat_line1.get_rect(center=(SCREEN_WIDTH // 2, 276)))
        surface.blit(stat_line2, stat_line2.get_rect(center=(SCREEN_WIDTH // 2, 318)))

        for i, (_, label) in enumerate(self.options):
            draw_menu_button(surface, self.rects[i], label, selected=(i == self.selected_idx))


# ===========================================================================
# VICTORY SCREEN (Defeated Subject Zero -> Credits & Return to Main Menu)
# ===========================================================================
class VictoryScreen:
    def __init__(self):
        self.options = [
            ("MENU", "RETURN TO MAIN MENU"),
            ("LEVEL_SELECT", "REPLAY ANY SECTOR"),
        ]
        self.selected_idx = 0
        self.rects = [
            pygame.Rect(SCREEN_WIDTH // 2 - 340 + i * 360, 616, 320, 58)
            for i in range(len(self.options))
        ]

    def reset(self):
        self.selected_idx = 0

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_a, pygame.K_d, pygame.K_UP, pygame.K_DOWN):
                self.selected_idx = (self.selected_idx + 1) % len(self.options)
                Assets.play_sfx("pickup")
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                Assets.play_sfx("pickup")
                return self.options[self.selected_idx][0]
        elif event.type == pygame.MOUSEMOTION:
            for i, r in enumerate(self.rects):
                if r.collidepoint(event.pos):
                    self.selected_idx = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, r in enumerate(self.rects):
                if r.collidepoint(event.pos):
                    self.selected_idx = i
                    Assets.play_sfx("pickup")
                    return self.options[i][0]
        return None

    def draw(self, surface, stats):
        draw_tiled_background(surface, "courtyard")
        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((8, 22, 16, 208))
        surface.blit(dim, (0, 0))

        title = Assets.fonts["title"].render("OUTBREAK CONTAINED — VICTORY!", True, COLOR_BIO_GREEN)
        surface.blit(title, title.get_rect(midtop=(SCREEN_WIDTH // 2, 46)))

        sub = Assets.fonts["h2"].render(
            "Subject Zero neutralized! All 5 Quarantine Sectors & Ground Zero cleared.",
            True,
            COLOR_WHITE,
        )
        surface.blit(sub, sub.get_rect(midtop=(SCREEN_WIDTH // 2, 114)))

        # Final Mission Stats Banner
        stat_box = pygame.Rect(SCREEN_WIDTH // 2 - 420, 158, 840, 74)
        pygame.draw.rect(surface, COLOR_BG_PANEL, stat_box, border_radius=10)
        pygame.draw.rect(surface, COLOR_BIO_GREEN, stat_box, 2, border_radius=10)
        s_txt = Assets.fonts["h2"].render(
            f"TOTAL KILLS: {stats.total_kills}    |    FINAL SCORE: {stats.total_score}    |    ACCURACY: {stats.accuracy_pct()}%",
            True,
            COLOR_AMBER,
        )
        surface.blit(s_txt, s_txt.get_rect(center=stat_box.center))

        # In-Game Team & CC0 Asset Credits Panel (Slide 20 Video Demo item #6!)
        cred_box = pygame.Rect(SCREEN_WIDTH // 2 - 460, 252, 920, 336)
        pygame.draw.rect(surface, COLOR_BG_PANEL, cred_box, border_radius=10)
        pygame.draw.rect(surface, COLOR_CYAN, cred_box, 2, border_radius=10)

        ch = Assets.fonts["h2"].render("DEVELOPMENT TEAM & ASSET CREDITS (CC0 1.0)", True, COLOR_CYAN)
        surface.blit(ch, ch.get_rect(midtop=(SCREEN_WIDTH // 2, cred_box.y + 16)))

        for idx, (member, role) in enumerate(TEAM_MEMBERS):
            y = cred_box.y + 62 + idx * 36
            m_s = Assets.fonts["bold"].render(f"{member:<20}", True, COLOR_AMBER)
            r_s = Assets.fonts["body"].render(role, True, COLOR_WHITE)
            surface.blit(m_s, (cred_box.x + 36, y))
            surface.blit(r_s, (cred_box.x + 265, y))

        license_note = Assets.fonts["small_bold"].render(
            "All 43 PNG sprites, tiles, props & WAV audio files are original team creations (CC0 1.0) — see assets/CREDITS.txt",
            True,
            COLOR_BIO_GREEN,
        )
        surface.blit(license_note, license_note.get_rect(midbottom=(SCREEN_WIDTH // 2, cred_box.bottom - 16)))

        for i, (_, label) in enumerate(self.options):
            draw_menu_button(surface, self.rects[i], label, selected=(i == self.selected_idx))

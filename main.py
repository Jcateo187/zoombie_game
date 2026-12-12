
import os
import sys

# Ensure imports work regardless of the current working directory (clean-copy safe!)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pygame
from settings import (
    GAME_TITLE,
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    FPS,
    COLOR_AMBER,
    COLOR_WHITE,
    Assets,
    CampaignStats,
    can_select,
    can_select_boss,
    highest_unlocked_level,
)
from menu import MainMenuScreen, LevelSelectScreen
from level import GameLevel
from boss import BossFightScreen
from screens import PauseOverlay, GameOverScreen, VictoryScreen


class ZombieShooterApp:
    """Short state-switching controller for all screens (Slide 10 & Slide 12)."""

    def __init__(self):
        pygame.init()
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
        except pygame.error:
            pass

        self.screen = pygame.display.set_mode(
            (SCREEN_WIDTH, SCREEN_HEIGHT),
            pygame.RESIZABLE | pygame.SCALED,
        )
        pygame.display.set_caption(GAME_TITLE)
        self.clock = pygame.time.Clock()

        # Load all assets ONCE before the main loop (Lesson 3 & Slide 16)
        Assets.load_all()
        Assets.play_bgm("action")

        # Shared campaign stats & screen instances
        self.stats = CampaignStats()
        self.main_menu = MainMenuScreen()
        self.level_select = LevelSelectScreen()
        self.pause_overlay = PauseOverlay()
        self.game_over_screen = GameOverScreen()
        self.victory_screen = VictoryScreen()

        # Game state machine
        self.state = "MENU"
        self.paused = False
        self.current_level_num = 1
        self.active_stage = None
        self.running = True

    def start_level(self, level_num):
        """Launch Sector 1..5 only if unlocked by Slide 11 rule."""
        if not can_select(level_num):
            return
        self.current_level_num = level_num
        self.active_stage = GameLevel(level_num, self.stats)
        self.state = "LEVEL"
        self.paused = False
        Assets.play_bgm("action")

    def start_boss(self):
        """Launch Final Boss ONLY after Level 5 is completed."""
        if not can_select_boss():
            return
        self.current_level_num = 6
        self.active_stage = BossFightScreen(self.stats)
        self.state = "BOSS"
        self.paused = False
        Assets.play_bgm("boss")

    # -----------------------------------------------------------------------
    # 1. EVENTS (Ordered Game Loop Step 1)
    # -----------------------------------------------------------------------
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            # Pause handling during active level or boss (Esc freezes exact spot)
            if self.paused and self.state in ("LEVEL", "BOSS"):
                action = self.pause_overlay.handle_event(event)
                if action == "RESUME":
                    self.paused = False
                elif action == "RESTART":
                    if self.state == "LEVEL":
                        self.start_level(self.current_level_num)
                    else:
                        self.start_boss()
                elif action == "MENU":
                    self.paused = False
                    self.state = "MENU"
                    Assets.play_bgm("action")
                continue

            if self.state == "MENU":
                action = self.main_menu.handle_event(event)
                if action == "START":
                    self.start_level(highest_unlocked_level())
                elif action == "LEVEL_SELECT":
                    self.state = "LEVEL_SELECT"
                elif action == "QUIT":
                    self.running = False

            elif self.state == "LEVEL_SELECT":
                result = self.level_select.handle_event(event)
                if result:
                    kind, num = result
                    if kind == "MENU":
                        self.state = "MENU"
                    elif kind == "LEVEL":
                        self.start_level(num)
                    elif kind == "BOSS":
                        self.start_boss()

            elif self.state in ("LEVEL", "BOSS"):
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.paused = True
                    self.pause_overlay.reset()
                    continue
                if self.active_stage:
                    self.active_stage.handle_event(event)

            elif self.state == "GAME_OVER":
                action = self.game_over_screen.handle_event(event)
                if action == "RETRY":
                    if self.current_level_num <= 5:
                        self.start_level(self.current_level_num)
                    else:
                        self.start_boss()
                elif action == "LEVEL_SELECT":
                    self.state = "LEVEL_SELECT"
                    Assets.play_bgm("action")
                elif action == "MENU":
                    self.state = "MENU"
                    Assets.play_bgm("action")

            elif self.state == "VICTORY":
                action = self.victory_screen.handle_event(event)
                if action == "MENU":
                    self.state = "MENU"
                    Assets.play_bgm("action")
                elif action == "LEVEL_SELECT":
                    self.state = "LEVEL_SELECT"
                    Assets.play_bgm("action")

    # -----------------------------------------------------------------------
    # 2. UPDATE with dt (Ordered Game Loop Step 2)
    # -----------------------------------------------------------------------
    def update(self, dt):
        if self.state == "MENU":
            self.main_menu.update(dt)
        elif self.state == "LEVEL_SELECT":
            self.level_select.update(dt)
        elif self.state in ("LEVEL", "BOSS") and not self.paused and self.active_stage:
            outcome = self.active_stage.update(dt)
            if outcome == "LEVEL_COMPLETE":
                # Progress cleanly through Levels 1 -> 2 -> 3 -> 4 -> 5 -> Final Boss (Slide 10)
                if self.current_level_num < 5:
                    self.start_level(self.current_level_num + 1)
                else:
                    self.start_boss()
            elif outcome == "GAME_OVER":
                self.state = "GAME_OVER"
                self.game_over_screen.reset()
            elif outcome == "VICTORY":
                self.state = "VICTORY"
                self.victory_screen.reset()
                Assets.play_bgm("action")

    # -----------------------------------------------------------------------
    # 3. DRAW (Ordered Game Loop Step 3)
    # -----------------------------------------------------------------------
    def _draw_crosshair(self):
        """Draw tactical aiming reticle during active gameplay."""
        mx, my = pygame.mouse.get_pos()
        pygame.draw.circle(self.screen, COLOR_AMBER, (mx, my), 11, 2)
        pygame.draw.line(self.screen, COLOR_WHITE, (mx - 16, my), (mx - 6, my), 2)
        pygame.draw.line(self.screen, COLOR_WHITE, (mx + 6, my), (mx + 16, my), 2)
        pygame.draw.line(self.screen, COLOR_WHITE, (mx, my - 16), (mx, my - 6), 2)
        pygame.draw.line(self.screen, COLOR_WHITE, (mx, my + 6), (mx, my + 16), 2)

    def draw(self):
        in_combat = self.state in ("LEVEL", "BOSS") and not self.paused
        pygame.mouse.set_visible(not in_combat)

        if self.state == "MENU":
            self.main_menu.draw(self.screen)
        elif self.state == "LEVEL_SELECT":
            self.level_select.draw(self.screen)
        elif self.state in ("LEVEL", "BOSS") and self.active_stage:
            self.active_stage.draw(self.screen)
            if self.paused:
                self.pause_overlay.draw(self.screen)
            else:
                self._draw_crosshair()
        elif self.state == "GAME_OVER":
            self.game_over_screen.draw(self.screen, self.stats)
        elif self.state == "VICTORY":
            self.victory_screen.draw(self.screen, self.stats)

    # -----------------------------------------------------------------------
    # 4. MAIN LOOP: Events -> Update(dt) -> Draw -> Flip (Slide 16)
    # -----------------------------------------------------------------------
    def run(self):
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
            self.handle_events()
            self.update(dt)
            self.draw()
            pygame.display.flip()
        pygame.quit()


if __name__ == "__main__":
    ZombieShooterApp().run()

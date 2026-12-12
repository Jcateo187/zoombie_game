"""
settings.py
Central configuration for "DEAD SECTOR: Zombie Shooter".
Holds:
  - Window sizes, arena bounds, colors, speeds, and weapon specs (Lesson 1 & 2)
  - Slide 11 Level Lock Rule: unlocked[], boss_unlocked, finish_level(n), can_select(n)
  - Single-load Asset Manager using os.path, convert(), convert_alpha(),
    sprite-sheet slicing, transform.scale(), and transform.flip() (Lesson 3)
  - Shared CampaignStats & reusable HUD/button drawing helpers (no copy-paste!)
"""

import os
import pygame

# ---------------------------------------------------------------------------
# WINDOW & ARENA DIMENSIONS (Lesson 1 & 2)
# ---------------------------------------------------------------------------
GAME_TITLE = "DEAD SECTOR: Zombie Shooter"
GAME_SUBTITLE = "2D Top-Down Quarantine Survival Shooter"
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
TILE_SIZE = 64

# Playable arena bounds below the top tactical HUD bar (Screen Limits - Lesson 2)
HUD_HEIGHT = 76
ARENA_LEFT = 28
ARENA_TOP = HUD_HEIGHT + 12
ARENA_RIGHT = SCREEN_WIDTH - 28
ARENA_BOTTOM = SCREEN_HEIGHT - 24

# ---------------------------------------------------------------------------
# PLAYER BASE CONSTANTS (Lesson 2 - dt-based movement & combat)
# ---------------------------------------------------------------------------
PLAYER_SPEED = 245.0        # pixels per second
PLAYER_DASH_SPEED = 620.0   # pixels per second during tactical roll/dash
PLAYER_DASH_TIME = 0.16     # seconds
PLAYER_DASH_COOLDOWN = 1.15 # seconds
PLAYER_MAX_HP = 100
PLAYER_MAX_LIVES = 3
PLAYER_RADIUS = 18

# ---------------------------------------------------------------------------
# TACTICAL ZOMBIE SHOOTER COLOR PALETTE (Lesson 1)
# ---------------------------------------------------------------------------
COLOR_BG_DARK = (12, 15, 19)
COLOR_BG_PANEL = (20, 25, 32)
COLOR_BG_CARD = (28, 35, 44)
COLOR_BG_LOCKED = (46, 49, 56)       # Clearly grey for locked levels (Slide 3 & 11)
COLOR_BORDER_LOCKED = (82, 86, 94)

COLOR_BIO_GREEN = (92, 235, 108)
COLOR_AMBER = (242, 192, 58)
COLOR_CRIMSON = (224, 48, 58)
COLOR_BLOOD = (145, 22, 28)
COLOR_CYAN = (76, 224, 245)
COLOR_ORANGE = (245, 132, 46)
COLOR_PURPLE = (196, 86, 245)
COLOR_WHITE = (240, 244, 248)
COLOR_GREY = (142, 150, 162)
COLOR_DARK_GREY = (74, 80, 90)

# ---------------------------------------------------------------------------
# PROJECT GROUP MEMBERS & ROLES (Slide 22)
# ---------------------------------------------------------------------------
TEAM_MEMBERS = [
    ("James Cateo", "Lead Programmer (main.py, game loop, state machine)"),
    ("Jason Bryle Ellama", "Level & Boss Designer (level.py, boss.py, lock rule)"),
    ("Josh Matthew Claur", "Combat & AI Engineer (weapons, zombie AI, hazards)"),
    ("Jezar Purlas", "Artist & Asset Manager (spritesheets, tiles, CREDITS.txt)"),
    ("Fritz Tayongtong", "UI & Audio Designer (menu.py, screens.py, WAV audio)"),
    ("Clark Andrew Torres", "QA & Documentation Lead (README, Design Doc, testing)"),
]

# ---------------------------------------------------------------------------
# WEAPON ARSENAL (Top-Down Zombie Shooter Classics — Unlock across Sectors)
# ---------------------------------------------------------------------------
WEAPONS = {
    1: {
        "name": "9mm Tactical Pistol",
        "short": "PISTOL",
        "damage": 26,
        "fire_rate": 0.24,      # seconds between shots
        "bullet_speed": 760.0,
        "pellets": 1,
        "spread_deg": 2.5,
        "mag_size": 15,
        "reload_time": 0.95,
        "infinite_reserve": True,
        "pierce": False,
        "color": (255, 230, 120),
        "sfx": "pistol",
        "unlock_level": 1,
    },
    2: {
        "name": "M870 Combat Shotgun",
        "short": "SHOTGUN",
        "damage": 19,
        "fire_rate": 0.68,
        "bullet_speed": 690.0,
        "pellets": 6,
        "spread_deg": 18.0,
        "mag_size": 8,
        "reload_time": 1.35,
        "infinite_reserve": False,
        "pierce": False,
        "color": (255, 165, 65),
        "sfx": "shotgun",
        "unlock_level": 1,
    },
    3: {
        "name": "M4A1 Assault Rifle",
        "short": "RIFLE",
        "damage": 22,
        "fire_rate": 0.105,
        "bullet_speed": 840.0,
        "pellets": 1,
        "spread_deg": 4.5,
        "mag_size": 30,
        "reload_time": 1.25,
        "infinite_reserve": False,
        "pierce": False,
        "color": (255, 245, 175),
        "sfx": "rifle",
        "unlock_level": 3,
    },
    4: {
        "name": "X-9 Plasma Repeater",
        "short": "PLASMA",
        "damage": 38,
        "fire_rate": 0.16,
        "bullet_speed": 920.0,
        "pellets": 1,
        "spread_deg": 1.5,
        "mag_size": 24,
        "reload_time": 1.30,
        "infinite_reserve": False,
        "pierce": True,
        "color": (85, 240, 255),
        "sfx": "plasma",
        "unlock_level": 5,
    },
}

# ---------------------------------------------------------------------------
# THE LEVEL LOCK RULE (EXACT Slide 11 Implementation)
# ---------------------------------------------------------------------------
# Level 1 starts unlocked. Finishing level n unlocks level n + 1.
# Boss unlocks ONLY after Level 5 is finished.
# Progress is preserved while the game runs across menus and retries.
unlocked = [True, False, False, False, False]
boss_unlocked = False


def finish_level(n):  # n = 1 to 5
    """Unlock the next level, or unlock the Final Boss after Level 5."""
    global boss_unlocked
    if n < 5:
        unlocked[n] = True      # open next level (0-indexed: level n+1 is index n)
    else:
        boss_unlocked = True    # boss opens only after Level 5


def can_select(n):
    """Return True if level n (1 to 5) is unlocked, False if locked."""
    if 1 <= n <= 5:
        return unlocked[n - 1]  # False = locked
    return False


def can_select_boss():
    """Return True only after Level 5 is finished."""
    return boss_unlocked


def highest_unlocked_level():
    """Return the highest unlocked playable sector (1 to 5)."""
    for idx in range(4, -1, -1):
        if unlocked[idx]:
            return idx + 1
    return 1


# ---------------------------------------------------------------------------
# SHARED CAMPAIGN STATS (Kept across the run for Victory/Game Over display)
# ---------------------------------------------------------------------------
class CampaignStats:
    def __init__(self):
        self.total_kills = 0
        self.total_score = 0
        self.shots_fired = 0
        self.shots_hit = 0
        self.last_sector_name = "Sector 1"

    def accuracy_pct(self):
        if self.shots_fired <= 0:
            return 0
        return min(100, int((self.shots_hit / self.shots_fired) * 100))


# ---------------------------------------------------------------------------
# SINGLE-LOAD ASSET MANAGER (Lesson 3: os.path, convert, sprite sheets, flip, scale)
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.path.join(BASE_DIR, "assets")


def slice_spritesheet(sheet, frame_count):
    """Slice a horizontal PNG spritesheet into individual Surface frames."""
    fw = sheet.get_width() // frame_count
    fh = sheet.get_height()
    frames = []
    for i in range(frame_count):
        frame = pygame.Surface((fw, fh), pygame.SRCALPHA)
        frame.blit(sheet, (0, 0), (i * fw, 0, fw, fh))
        frames.append(frame)
    return frames


class Assets:
    loaded = False
    tiles = {}
    player_frames = []
    player_frames_flipped = []   # Demonstrates pygame.transform.flip (Lesson 3)
    zombie_frames = {}           # {type_name: [frame0, frame1, frame2, frame3]}
    boss_sprites = {}            # {"phase1", "phase2", "phase3", "hit"}
    props = {}
    sounds = {}
    bgm_paths = {}
    current_bgm = None
    fonts = {}

    @classmethod
    def _load_opaque(cls, filename):
        """Load opaque background PNG with os.path + convert() for fast blitting."""
        path = os.path.join(ASSET_DIR, filename)
        return pygame.image.load(path).convert()

    @classmethod
    def _load_alpha(cls, filename):
        """Load transparent sprite PNG with os.path + convert_alpha()."""
        path = os.path.join(ASSET_DIR, filename)
        return pygame.image.load(path).convert_alpha()

    @classmethod
    def load_all(cls):
        """Load all images, sounds, and fonts ONCE before the main game loop."""
        if cls.loaded:
            return

        # 1. Tiled sector floor textures (opaque -> convert())
        tile_themes = ["courtyard", "alley", "subway", "lab", "checkpoint", "boss"]
        for theme in tile_themes:
            cls.tiles[theme] = [
                cls._load_opaque(f"tile_{theme}_0.png"),
                cls._load_opaque(f"tile_{theme}_1.png"),
            ]

        # 2. Player 4-frame spritesheet (transparent -> convert_alpha() + flip)
        player_sheet = cls._load_alpha("player_sheet.png")
        cls.player_frames = slice_spritesheet(player_sheet, 4)
        cls.player_frames_flipped = [
            pygame.transform.flip(f, True, False) for f in cls.player_frames
        ]

        # 3. Zombie 4-frame spritesheets
        zombie_types = ["shambler", "sprinter", "spitter", "boomer", "juggernaut"]
        for ztype in zombie_types:
            sheet = cls._load_alpha(f"zombie_{ztype}.png")
            cls.zombie_frames[ztype] = slice_spritesheet(sheet, 4)

        # 4. Final Boss phase sprites + hit flash (plus scaled preview icon using transform.scale)
        for key in ("phase1", "phase2", "phase3", "hit"):
            cls.boss_sprites[key] = cls._load_alpha(f"boss_{key}.png")
        cls.boss_sprites["icon"] = pygame.transform.scale(cls.boss_sprites["phase1"], (48, 48))

        # 5. Obstacles, hazards, pickups, extraction pad
        prop_files = {
            "barricade": "prop_barricade.png",
            "crate": "prop_crate.png",
            "barrel": "prop_barrel.png",
            "objective": "pickup_objective.png",
            "medkit": "pickup_medkit.png",
            "ammo": "pickup_ammo.png",
            "extraction": "extraction_pad.png",
            "vent": "hazard_vent.png",
        }
        for key, fname in prop_files.items():
            cls.props[key] = cls._load_alpha(fname)

        # 6. Sound effects (gracefully skipped if audio hardware unavailable)
        sfx_files = [
            "pistol", "shotgun", "rifle", "plasma", "reload",
            "explosion", "zombie_hit", "player_hurt", "pickup",
            "locked", "victory",
        ]
        if pygame.mixer.get_init():
            for name in sfx_files:
                path = os.path.join(ASSET_DIR, f"sfx_{name}.wav")
                if os.path.exists(path):
                    snd = pygame.mixer.Sound(path)
                    snd.set_volume(0.45 if name != "explosion" else 0.60)
                    cls.sounds[name] = snd

        cls.bgm_paths = {
            "action": os.path.join(ASSET_DIR, "bgm_action.wav"),
            "boss": os.path.join(ASSET_DIR, "bgm_boss.wav"),
        }

        # 7. Shared Fonts
        cls.fonts = {
            "title": pygame.font.SysFont("consolas", 54, bold=True),
            "h1": pygame.font.SysFont("consolas", 36, bold=True),
            "h2": pygame.font.SysFont("consolas", 24, bold=True),
            "body": pygame.font.SysFont("consolas", 18, bold=False),
            "bold": pygame.font.SysFont("consolas", 18, bold=True),
            "small": pygame.font.SysFont("consolas", 14, bold=False),
            "small_bold": pygame.font.SysFont("consolas", 14, bold=True),
        }

        cls.loaded = True

    @classmethod
    def play_sfx(cls, name):
        snd = cls.sounds.get(name)
        if snd is not None:
            snd.play()

    @classmethod
    def play_bgm(cls, track_name):
        """Loop background music smoothly without restarting if already playing."""
        if not pygame.mixer.get_init():
            return
        if cls.current_bgm == track_name:
            return
        path = cls.bgm_paths.get(track_name)
        if path and os.path.exists(path):
            try:
                pygame.mixer.music.load(path)
                pygame.mixer.music.set_volume(0.28)
                pygame.mixer.music.play(-1)
                cls.current_bgm = track_name
            except pygame.error:
                pass


# ---------------------------------------------------------------------------
# REUSABLE DRAWING HELPERS (Lesson 1 & 3 — eliminates copy-pasted UI code!)
# ---------------------------------------------------------------------------
def draw_tiled_background(surface, theme_name, top_y=0):
    """Tile 64x64 background textures across the screen with deterministic variety."""
    variants = Assets.tiles.get(theme_name)
    if not variants:
        surface.fill(COLOR_BG_DARK)
        return
    cols = (SCREEN_WIDTH // TILE_SIZE) + 1
    rows = (SCREEN_HEIGHT // TILE_SIZE) + 1
    for r in range(rows):
        y = top_y + r * TILE_SIZE
        if y >= SCREEN_HEIGHT:
            break
        for c in range(cols):
            # Deterministic pseudo-random pattern so floor looks natural, never flickers
            idx = 1 if ((c * 7 + r * 13) % 5 == 0) else 0
            surface.blit(variants[idx], (c * TILE_SIZE, y))


def draw_menu_button(surface, rect, text, selected=False, disabled=False):
    """Reusable tactical button drawn with pygame.draw.rect (Lesson 1)."""
    if disabled:
        bg = COLOR_BG_LOCKED
        border = COLOR_BORDER_LOCKED
        fg = COLOR_GREY
    elif selected:
        bg = (44, 68, 52)
        border = COLOR_BIO_GREEN
        fg = COLOR_WHITE
    else:
        bg = COLOR_BG_CARD
        border = (62, 74, 88)
        fg = (205, 212, 222)

    pygame.draw.rect(surface, bg, rect, border_radius=8)
    pygame.draw.rect(surface, border, rect, 3 if selected else 2, border_radius=8)

    if selected and not disabled:
        # Tactical left accent bar
        pygame.draw.rect(surface, COLOR_AMBER, (rect.x + 6, rect.y + 8, 5, rect.height - 16), border_radius=2)

    label = Assets.fonts["h2"].render(text, True, fg)
    surface.blit(label, label.get_rect(center=rect.center))


def draw_top_hud(surface, sector_label, objective_text, player_hp, max_hp, lives,
                 weapon_name, mag, mag_max, reserve_text, reloading, score, kills):
    """Shared top tactical HUD bar used across Levels 1-5 and the Final Boss."""
    # HUD bar backdrop
    pygame.draw.rect(surface, (14, 18, 24), (0, 0, SCREEN_WIDTH, HUD_HEIGHT))
    pygame.draw.line(surface, (52, 68, 78), (0, HUD_HEIGHT - 1), (SCREEN_WIDTH, HUD_HEIGHT - 1), 2)

    # Left: HP bar (pygame.draw.rect) & Lives indicators
    hp_ratio = max(0.0, min(1.0, player_hp / max(1, max_hp)))
    hp_rect = pygame.Rect(20, 14, 210, 20)
    pygame.draw.rect(surface, (36, 22, 26), hp_rect, border_radius=4)
    hp_col = COLOR_BIO_GREEN if hp_ratio > 0.5 else (COLOR_AMBER if hp_ratio > 0.25 else COLOR_CRIMSON)
    pygame.draw.rect(surface, hp_col, (hp_rect.x, hp_rect.y, int(hp_rect.width * hp_ratio), hp_rect.height), border_radius=4)
    pygame.draw.rect(surface, COLOR_WHITE, hp_rect, 1, border_radius=4)
    hp_txt = Assets.fonts["small_bold"].render(f"HP {int(player_hp)}/{max_hp}", True, COLOR_WHITE)
    surface.blit(hp_txt, (hp_rect.x + 8, hp_rect.y + 3))

    # Lives badges (Lesson 1 shapes)
    lives_lbl = Assets.fonts["small_bold"].render("LIVES:", True, COLOR_GREY)
    surface.blit(lives_lbl, (20, 44))
    for i in range(PLAYER_MAX_LIVES):
        lx = 82 + i * 28
        ly = 43
        col = COLOR_CRIMSON if i < lives else (46, 50, 58)
        pygame.draw.rect(surface, col, (lx, ly, 20, 18), border_radius=4)
        pygame.draw.rect(surface, COLOR_WHITE if i < lives else COLOR_DARK_GREY, (lx, ly, 20, 18), 1, border_radius=4)
        if i < lives:
            pygame.draw.rect(surface, COLOR_WHITE, (lx + 8, ly + 4, 4, 10))
            pygame.draw.rect(surface, COLOR_WHITE, (lx + 5, ly + 7, 10, 4))

    # Center: Sector Title + Mission Objective (centered in middle band with clean spacing)
    sec_surf = Assets.fonts["bold"].render(sector_label, True, COLOR_AMBER)
    surface.blit(sec_surf, sec_surf.get_rect(midtop=(565, 12)))
    obj_surf = Assets.fonts["small_bold"].render(objective_text, True, COLOR_CYAN)
    surface.blit(obj_surf, obj_surf.get_rect(midtop=(565, 42)))

    # Right: Active Weapon, Ammo / Reload, Score & Kills
    wpn_col = COLOR_AMBER if not reloading else COLOR_ORANGE
    ammo_str = "RELOADING..." if reloading else f"{mag}/{mag_max} [{reserve_text}]"
    wpn_surf = Assets.fonts["bold"].render(f"{weapon_name} | {ammo_str}", True, wpn_col)
    surface.blit(wpn_surf, wpn_surf.get_rect(topright=(SCREEN_WIDTH - 20, 12)))

    stat_surf = Assets.fonts["small_bold"].render(
        f"KILLS: {kills}  |  SCORE: {score}  |  [1-4] [R] [SHIFT] [ESC]",
        True,
        COLOR_GREY,
    )
    surface.blit(stat_surf, stat_surf.get_rect(topright=(SCREEN_WIDTH - 20, 44)))

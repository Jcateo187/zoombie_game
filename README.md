# DEAD SECTOR: Zombie Shooter

**Genre:** 2D Top-Down Zombie Shooter  
**Built With:** Python & Pygame only (plus standard modules `os`, `math`, `random`, `sys`, `wave`, `struct`)  
**Pitch:** Fight through five escalating quarantine sectors—blasting zombie hordes, triggering chain barrel explosions, dodging toxic vents and security lasers—to unlock Ground Zero and destroy the three-phase Bio-Tyrant, **Subject Zero**.

---

## How to Run the Game

Make sure `pygame` (or `pygame-ce`) is installed, then run:

```powershell
python main.py
```

*(Or from any directory: `python "d:\python\jgroup\zombiegame\main.py"` — all asset paths use `os.path.join(BASE_DIR, "assets", ...)` so clean-copy ZIP runs work from anywhere.)*

To regenerate all 43 CC0 PNG sprites, tiles, WAV audio files, and `assets/CREDITS.txt`:

```powershell
python generate_assets.py
```

---

## Controls

| Input | Action |
| :--- | :--- |
| **W / A / S / D** or **Arrow Keys** | Move Trooper (held-key movement with `dt`) / Navigate menus |
| **Mouse Aim + Left Click** (or **Space / J**) | Aim & Fire Weapon (supports both mouse + keyboard shooting) |
| **1 / 2 / 3 / 4** (or **Mouse Wheel**) | Switch Weapons: `[1]` 9mm Pistol, `[2]` M870 Shotgun, `[3]` M4A1 Rifle *(Sector 3+)*, `[4]` X-9 Plasma *(Sector 5+)* |
| **R** | Reload active weapon magazine |
| **Left Shift** | Tactical Dodge Dash (brief invulnerability + ghost trail) |
| **Enter** | Select menu button or deploy into unlocked sector |
| **Esc** | Pause Mission (`Resume` returns to the exact spot) / Back from Level Select |

---

## Five Progressive Levels & Final Boss (Slide 8 & Slide 9)

| Sector | Theme | Goal | New Mechanic Introduced | How It Gets Harder |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Quarantine Courtyard** | Collect 3 Bio-Samples, clear zombies, reach Helipad | Core top-down shooting, reload, ammo/medkit pickups | Wide open asphalt courtyard & slow Shambler zombies |
| **2** | **Deadlock Alley** | Collect 3 Power Cells, clear zombies, reach Helipad | **Street Barricades & Exploding Fuel Barrels** | Narrower cover corridors + fast Sprinter zombies |
| **3** | **Subway Tunnels** | Collect 4 Keycards, clear zombies, reach Helipad | **Patrolling Acid Spitters** + **[3] M4A1 Assault Rifle** | Waypoint patrol squads firing ranged acid bolts |
| **4** | **Bio-Lab Ruins** | Collect 4 Antivirus Cores, clear zombies, reach Helipad | **Timed Toxic Steam Vents & Moving Lasers (`dt`)** + **Toxic Boomers** | Timed hazard corridors + enemies that explode on death |
| **5** | **Military Checkpoint** | Collect 4 Launch Codes, clear gauntlet, reach Helipad | **Riot Juggernaut Mini-Boss** + **[4] X-9 Plasma Rifle** | Combines barricades, barrels, patrols, vents, lasers, and a 460-HP Mini-Boss |
| **Boss** | **Ground Zero Chamber** | Defeat **Subject Zero** *(Unlocks only after Sector 5)* | **3-Phase Boss + `pygame.draw.rect` Health Bar + Hit Flash** | 1200 HP across 3 phases (`100%–66%`, `66%–33%`, `33%–0%`) with color changes |

---

## Project Folder Structure (Exact Slide 12 Layout)

```text
zombiegame/
  main.py             # Window setup, load assets once, ordered loop, screen state switching
  settings.py         # Sizes, colors, weapons, Slide 11 Level Lock Rule, single-load Assets
  menu.py             # Main Menu (Start, Level Select, Quit) & Level Select with grey locks
  level.py            # ONE reusable GameLevel engine driven by LEVEL_DATA (Levels 1 to 5)
  boss.py             # 3-Phase Final Boss Fight (Subject Zero) + pygame.draw.rect health bar
  screens.py          # Pause (Esc), Game Over (Retry / Main Menu), Victory (Credits + Menu)
  generate_assets.py  # Generates all 43 original CC0 PNG/WAV assets & CREDITS.txt
  assets/             # 43 pre-generated PNG spritesheets/tiles/props & WAV audio files
    CREDITS.txt       # Complete asset register & CC0 1.0 license credits
  README.md           # Project overview, controls, levels, and Criteria Defense Map
  DESIGN_DOCUMENT.md  # Full Design Document, Progress Report, and Video Demo script
```

---

## Criteria Defense Map (Where to Find Every Rubric Requirement)

Use this quick reference during **Instructor Code Analysis (Slide 16)** and **Live Defense (Slides 19 & 21)**:

| Grading / Code Analysis Criterion | Exact File & Symbol to Show in Defense |
| :--- | :--- |
| **Python & Pygame only** (Slide 2, 22) | All `.py` files import only `pygame` and stdlib (`os`, `math`, `random`, `sys`, `wave`, `struct`) |
| **One file per screen & short `main.py`** (Slide 12, 16) | `main.py` (state switcher only), `settings.py`, `menu.py`, `level.py`, `boss.py`, `screens.py` |
| **Ordered game loop + `dt`** (Slide 13, 16) | `main.py` -> `ZombieShooterApp.run()`: `dt = clock.tick(FPS)/1000.0` -> `handle_events()` -> `update(dt)` -> `draw()` -> `pygame.display.flip()` |
| **Main Menu (Start, Level Select, Quit) with Arrow Keys + Enter** (Slide 3) | `menu.py` -> `MainMenuScreen.handle_event()` & `MainMenuScreen.draw()` |
| **Level Select with grey locked levels** (Slide 3, 11) | `menu.py` -> `LevelSelectScreen._attempt_select()` & `draw()` (`COLOR_BG_LOCKED` + padlock icon) |
| **Exact Slide 11 Level Lock Rule & persistent progress** | `settings.py` -> `unlocked`, `boss_unlocked`, `finish_level(n)`, `can_select(n)`, `can_select_boss()` |
| **Levels 1–5 reuse ONE file differing only by data** (Slide 12, 16) | `level.py` -> `LEVEL_DATA` (data dictionary for Sectors 1–5) + single `GameLevel` class |
| **Zero copy-pasted combat/UI code** (Slide 16) | `settings.py` (`draw_tiled_background`, `draw_menu_button`, `draw_top_hud`); `boss.py` imports `Trooper`, `Bullet`, `Particle`, `Pickup`, `Zombie` directly from `level.py` |
| **Held-key movement (`dt`), one-time keys, screen limits** (Lesson 2, Slide 16) | `level.py` -> `Trooper.update()` (`pygame.key.get_pressed()`, `clamp()` to `ARENA_*`); `main.py` (`KEYDOWN` `K_ESCAPE` pause) |
| **Assets loaded ONCE, `os.path`, `convert()` / `convert_alpha()`** (Lesson 3, Slide 16) | `main.py` calls `Assets.load_all()` before `while self.running`; `settings.py` -> `Assets._load_opaque()` (`convert()`) & `_load_alpha()` (`convert_alpha()`) |
| **Tiled backgrounds, spritesheets, `flip`, `scale`, `rotate`** (Lesson 3, Slide 13) | `draw_tiled_background()` (`settings.py`), `slice_spritesheet()` (`settings.py`), `transform.flip` & `transform.scale` (`settings.py`, `menu.py`), `transform.rotate` (`level.py` -> `draw_rotated_sprite()`) |
| **3-Phase Final Boss + `pygame.draw.rect` Health Bar + Hit Flash** (Slide 9) | `boss.py` -> `SubjectZeroBoss.current_phase()` (`100%-66%-33%-0%`), `boss_phase1/2/3.png`, `boss_hit.png`, `BossFightScreen._draw_boss_health_bar()` |
| **Pause (`Esc` -> exact spot), Game Over, Victory -> Menu** (Slide 3, 10) | `screens.py` -> `PauseOverlay`, `GameOverScreen`, `VictoryScreen`; `main.py` preserves `self.active_stage` while `self.paused = True` |
| **Licensed Assets & Complete `CREDITS.txt`** (Slide 3, 16, 21) | `assets/CREDITS.txt` lists all 43 PNG/WAV assets with creator & `CC0 1.0` license; also shown on `VictoryScreen` |

---

## Team Roles (Slide 22)

| Member | Role & Ownership |
| :--- | :--- |
| **James Cateo** | Lead Programmer — `main.py`, ordered game loop, screen state machine |
| **Jason Bryle Ellama** | Level & Boss Designer — `level.py` (`LEVEL_DATA`), Slide 11 lock rule, `boss.py` 3-phase AI |
| **Josh Matthew Claur** | Combat & AI Engineer — `Trooper` weapon arsenal, zombie AI archetypes, collision & hazards |
| **Jezar Purlas** | Artist & Asset Manager — `generate_assets.py` spritesheets, tiles, boss art, `assets/CREDITS.txt` |
| **Fritz Tayongtong** | UI & Audio Designer — `menu.py`, `screens.py`, HUD, synthesized WAV gunshots & BGMs |
| **Clark Andrew Torres** | QA & Documentation Lead — `README.md`, `DESIGN_DOCUMENT.md`, clean-copy & criteria testing |

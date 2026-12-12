# Design Document & Progress Report: *DEAD SECTOR: Zombie Shooter*

---

## Part 1: Game Concept (Week 1 Design Document Checklist — Slide 6)

* **Title:** *DEAD SECTOR: Zombie Shooter*
* **Genre:** 2D Top-Down Zombie Shooter
* **One-Sentence Pitch:** A quarantine strike trooper fights through five locked infected city sectors—blasting zombie hordes, detonating fuel barrels, and dodging bio-lab hazards—to breach Ground Zero and eliminate the three-phase Bio-Tyrant, **Subject Zero**.
* **Core Loop (Every Few Seconds):**
  1. Move across the tiled quarantine sector using held-key movement (`WASD` / `Arrow Keys` with `dt`) and tactical dodges (`Shift`) while navigating barricades and timed hazards.
  2. Aim with the mouse (or keyboard direction) and fire pistols, shotguns, rifles, or plasma rounds (`Left Click` / `Space`) to eliminate Shamblers, Sprinters, Acid Spitters, Toxic Boomers, and Juggernauts while managing magazine reloads (`R`).
  3. Collect dropped Ammo Crates and Medkits, secure every Sector Objective canister, clear the remaining zombies, and sprint onto the green **Extraction Helipad** to unlock the next sector.
* **Story & Theme:**
  After a containment breach at Bio-Lab 04 turned the metropolitan quarantine zone into a wasteland of mutated undead, the city was sealed into five progressively deadlier lockdown sectors. Deployed as the sole surviving Vanguard Trooper, you must recover critical bio-samples, power cells, keycards, antivirus cores, and launch codes to unlock **Ground Zero** and neutralize **Subject Zero** before the outbreak spreads beyond the perimeter.
* **Controls:**
  * `W / A / S / D` or `Arrow Keys`: Move Trooper (in-game) / Navigate buttons & sector cards (in menus)
  * `Enter`: Select menu button / Deploy into unlocked sector
  * `Mouse Aim + Left Click` (or `Space` / `J`): Aim and fire equipped weapon
  * `1` / `2` / `3` / `4` (or Mouse Wheel): Switch between 9mm Pistol, M870 Shotgun, M4A1 Rifle, and X-9 Plasma Repeater
  * `R`: Reload magazine
  * `Left Shift`: Tactical Dodge Dash (brief invulnerability)
  * `Esc`: Pause mission (`Resume` returns to the exact spot)
* **Win & Lose Conditions:**
  * **Level Win Condition (Sectors 1–5):** Recover all Sector Objective items and eliminate all hostiles to unlock the Extraction Helipad, then step onto the Helipad to clear the sector and unlock the next one (`finish_level(n)`).
  * **Game Victory Condition:** Defeat all three phases of **Subject Zero** in the Ground Zero Final Boss Chamber.
  * **Lose Condition:** Losing all `3` lives reduces HP to `0` and opens the **Game Over** screen (`Retry Sector`, `Level Select`, or `Main Menu`), while preserving all unlocked sector progress.

---

## Part 2: Technical Plan (Slides 6, 8, 9, 10, 11, 12)

### Five-Level Progression Table & Final Boss (Slide 8)

| Level | Sector Theme | Clear Goal | New Mechanic Introduced | How It Gets Harder |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Quarantine Courtyard** *(Asphalt Plaza)* | Collect 3 Bio-Samples, clear 6 Shamblers, reach Helipad | Core top-down shooting, reload, ammo/medkit drops | Wide open courtyard & slow Shamblers (`80 px/s`) |
| **2** | **Deadlock Alley** *(Dark Streets)* | Collect 3 Power Cells, clear 8 zombies, reach Helipad | **Street Barricades & Exploding Fuel Barrels** | Narrower blocked paths + fast Sprinters (`138 px/s`) |
| **3** | **Subway Tunnels** *(Underground Metro)* | Collect 4 Keycards, clear 9 zombies, reach Helipad | **Patrolling Acid Spitters** + **[3] M4A1 Rifle** | Back-and-forth waypoint patrols + ranged acid projectiles |
| **4** | **Bio-Lab Ruins** *(Breached Lab)* | Collect 4 Antivirus Cores, clear 9 zombies, reach Helipad | **Timed Toxic Steam Vents & Moving Lasers (`dt`)** | Timed toxic cycles, oscillating laser beams, and exploding Boomers |
| **5** | **Military Checkpoint** *(Perimeter Gate)* | Collect 4 Launch Codes, defeat Juggernaut & horde, reach Helipad | **Riot Juggernaut Mini-Boss (460 HP)** + **[4] Plasma Rifle** | Combines all earlier mechanics + armored ranged Mini-Boss |
| **Boss** | **Ground Zero Chamber** *(Final Arena)* | Defeat **Subject Zero** *(Unlocks only after Level 5)* | **3-Phase Boss + `pygame.draw.rect` Health Bar + Hit Flash** | 1200 HP across 3 escalating phases with color mutations |

### Final Boss Fight Design (Slide 9)
* **Unlock Rule:** Opens **only after Level 5 is finished** (`boss_unlocked = True`).
* **Health Bar:** Drawn at the top of the Ground Zero arena using `pygame.draw.rect`, shrinking smoothly as Subject Zero takes damage, with clear `66%` and `33%` phase divider lines.
* **Phase 1 (`100%` to `66%` HP — Containment Breach):** Green Bio-Tyrant form (`boss_phase1.png`), steady readable 8-orb radial acid ring (`2.15s` cadence, `82 px/s` speed) so the player learns the boss rhythm.
* **Phase 2 (`66%` to `33%` HP — Crimson Mutation):** Boss mutates and **changes color** to Crimson/Orange (`boss_phase2.png`), speed jumps (`128 px/s`), radial ring grows to 10 faster orbs (`1.65s`), adds a **second pattern** (aimed 3-way Bio-Plasma Burst), and summons 2 Sprinter escorts.
* **Phase 3 (`33%` to `0%` HP — Apex Overdrive):** Boss mutates to Violet/Crimson (`boss_phase3.png`), speed rises (`162 px/s`), **combines all patterns with shorter gaps** (12-orb ring + 5-way burst + telegraphed **Tyrant Charge Lunge**).
* **Hit Flash:** Whenever Subject Zero is struck by a bullet, it **flashes bright white (`boss_hit.png`)** for `0.08s` so hits are unmistakable.

### Screen Flow Diagram (Slide 10)
`Main Menu` -> `Level Select` -> `Sector 1` -> `Sector 2` -> `Sector 3` -> `Sector 4` -> `Sector 5` -> `Final Boss (Ground Zero)` -> `Victory` -> `Main Menu`  
*(At any point in Sectors 1–5 or Boss: `Esc` opens `Pause` -> `Resume` returns to exact spot; losing all 3 lives opens `Game Over` -> `Retry` or `Main Menu` while preserving unlocked progress.)*

### Folder Structure & File Responsibilities (Slide 12)
* `main.py`: Initializes Pygame, loads all assets once before the loop, runs `events -> update(dt) -> draw -> flip`, and switches screen states.
* `settings.py`: Window constants, color palette, weapon database, exact Slide 11 Level Lock Rule, single-load `Assets` manager, and shared HUD/tile/button drawing functions.
* `menu.py`: `MainMenuScreen` (`Start`, `Level Select`, `Quit`) and `LevelSelectScreen` (grey locked cards + padlock icons).
* `level.py`: Reusable `GameLevel` class + `LEVEL_DATA` for Sectors 1–5, plus shared `Trooper`, `Bullet`, `Zombie`, `Pickup`, `Particle`, and `FloatingText` classes.
* `boss.py`: `SubjectZeroBoss` and `BossFightScreen` (reusing combat classes from `level.py` with zero copy-paste).
* `screens.py`: `PauseOverlay`, `GameOverScreen`, and `VictoryScreen` (with built-in team & CC0 asset credits).
* `generate_assets.py` & `assets/`: 43 original CC0 PNG spritesheets, floor tiles, props, boss art, WAV audio files, and `assets/CREDITS.txt`.

### Risks & Fallback Plans
* **Risk 1 (Broken asset paths when instructor unzips submission into a new folder):** Mitigated by resolving every file path with `os.path.join(BASE_DIR, "assets", filename)` and verifying via clean-copy test.
* **Risk 2 (Player runs out of ammo during Level 5 or Boss):** Mitigated by infinite reserve ammo on the `[1]` 9mm Tactical Pistol, auto-fallback when special ammo empties, and periodic Ammo/Medkit supply drops in the Boss Chamber.
* **Risk 3 (Missing audio hardware on test PC):** Mitigated by wrapping `pygame.mixer.init()` in safe `try/except` checks so the game runs crash-free even without speakers.

---

## Part 3: Friday Progress Report (Slides 15 & 17)

* **Progress Percentage:** **100%**
  * Main menu (Start, Level Select, Quit): `10% / 10%`
  * Level select with lock rule: `10% / 10%`
  * Levels 1 to 5 (8% each): `40% / 40%`
  * Final boss fight (3 phases + `pygame.draw.rect` health bar + hit flash): `15% / 15%`
  * Pause, Game Over, and Victory screens: `10% / 10%`
  * Assets, credits (`assets/CREDITS.txt`), and polish: `10% / 10%`
  * Code organization and `README.md`: `5% / 5%`
  * **Total: `100%`**

---

## Part 4: Video Demonstration Checklist (Slide 20 — 3 to 5 Minutes)

1. **0:00–0:35:** Show Title Screen & Main Menu; demonstrate `Up`/`Down` Arrow Keys + `Enter` working for Start, Level Select, and Quit.
2. **0:35–1:05:** Open Level Select; attempt to pick a grey **LOCKED** sector (e.g., Sector 2 or Ground Zero Boss) to show the buzzer + "ACCESS DENIED" lock rule in action.
3. **1:05–2:55:** Show quick gameplay clips of **Sectors 1 to 5**, highlighting each sector's unique new mechanic:
   * Sector 1: Core shooting, Bio-Samples, Extraction Helipad
   * Sector 2: Street barricades & chain exploding fuel barrels
   * Sector 3: Patrolling Acid Spitters & `[3]` M4A1 Assault Rifle
   * Sector 4: Timed Toxic Steam Vents, Moving Security Lasers & Boomers
   * Sector 5: Riot Juggernaut Mini-Boss, `[4]` Plasma Rifle, unlocking Ground Zero
4. **2:55–3:55:** Enter **Final Boss Fight (Subject Zero)**; show the `pygame.draw.rect` health bar shrinking across Phase 1 (Green), Phase 2 (Crimson color change + burst), Phase 3 (Violet Apex + Charge), and white hit flashes.
5. **3:55–4:25:** Show `Esc` Pause -> Resume at exact spot, Game Over screen (Retry / Main Menu), and Victory screen.
6. **4:25–4:45:** Show the in-game Credits panel on the Victory screen and open `assets/CREDITS.txt`.

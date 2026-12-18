# REFORGED verification · 18 December 2026

Windows desktop, isolated QA profiles. The 1.0.1 baseline passed 87 tests in 11.24 s. The final complete run passed **111 tests in 9.54 s**, zero failed or skipped. The existing suite remained intact. Ruff F checks passed. An early new snapshot test compared unrounded floats against four-decimal wire data. It now compares the complete canonical wire records.

## Coverage and limits

- Added 24 cases covering layout sizes and symmetry, rejection of unsafe positions, floating origin, release fire, cancellation, four held controls, independent sensitivity, Persian editor dispatch, Quick Battle, shared practice, particle cleanup, quality levels, old profile defaults, backups, audio sample bounds, team filtering, shield events, bot dodge and reaction, and delayed snapshots.
- The seeded networking test injects reordered and duplicate snapshots, variable delay, omissions and a 149-tick gap at the application layer. The existing socket tests separately cover disconnection, recovery, stale input, rematch, invalid messages and shutdown. Physical Wi-Fi interference was not simulated.
- Two actual Kivy processes completed two Foundry matches in each language direction over loopback. English host and Persian guest agreed on P2 wins at ticks 478 and 511. Persian host and English guest agreed on P1 wins at ticks 448 and 528 and on both ability counts. Run tools.lan_check with REVERSE_LAN=1 for the latter.
- Python 3.14 on Windows executed extracted bytecode from all three original APKs in isolated processes. Both earlier versions wrote sample profiles and backups with 981 XP, six badges, an unlocked kit, history, stats and custom settings. 1.1.0 loaded, saved, reopened and restored each successfully, including Persian from 1.0.1. Its packaged simulation completed a duel in 506 ticks. No live user profile was used.
- All 349 catalog entries per language pass coverage, substitution and rendering tests. Wave peaks stayed within 25,000 in 16-bit PCM. Playback mixing and physical speakers need listening tests.

## Three visual passes

1. Compared the original menu, garage, combat and results to new Kivy exports. Added opaque backing to the loadout above Quick Battle and the garage ability label. Gold comparison marks gained an explanation.
2. Inspected shared and solo framing, shot trails, smoke and hazard differentiation. Lifted arena floor illumination, enlarged tanks and labels, separated practice guidance from Pause and retained mirrored physical controls.
3. Inspected Persian text and English layouts on larger canvases. Shortened shared prompts and moved them below the wide arena. Reviewed final representative output at 1280×720, 1920×1080, 2160×1080, 2340×1080 and 2400×1080.

[Captures](screenshots/reforged/) include 28 PNGs per language at 720p, 14 each at four larger sizes, plus eight [paired comparisons](screenshots/reforged/compare/). These are actual app canvases from scripted sessions. XP, class choices and simulation times can differ. The home screen also serves as mode selection. The [35.7-second preview](https://github.com/sinadz670-art/NeonClash/releases/download/v1.1.0/reforged-preview.mp4) is silent H.264, 1280×720 at 30 FPS, recorded from the Kivy canvas with bot inputs, skipped countdowns and scene cuts. The optional encoder is a desktop tool only.

[Performance](PERFORMANCE_REPORT.md) · [Balance](BALANCE_REPORT.md) · [Android checklist](ANDROID_MANUAL_TEST_CHECKLIST.md)

## Scope limits

No Android device or emulator was connected. Hardware multitouch, phone performance, audio focus, real hotspot behavior and in-place installation remain open. The camera remains shared and fixed in scale per viewport. Baked lighting and bounded canvas effects replace the need for new shader support. Garage previews show cosmetic trails, rounds and moving turrets. Full ability demonstrations are available during play only. Statistics retain the previous layout, with updated shared styling. The simulation still runs duel rules. Team filtering and tactic records are preparatory work only.

---

# NEON CLASH verification

## 1.0.1 · 16 December 2026

Windows Python 3.14.4, Kivy 2.3.2, SDL2 text and NVIDIA OpenGL. The full suite passed **87 tests** in 8.53 seconds, including the original 72. The overlapping headless run passed 79 in 6.99 seconds with eight graphics tests deselected.

| Check | Observed result |
| --- | --- |
| Catalogs | 320 keys in each language. Matching argument names, successful substitutions, English fallback, indexed labels and literal lookups checked. |
| Typography | Both Vazirmatn fonts contain visible outlines for the checked Persian output. Tests cover joining, half-spaces, ezafe, logical wrapping, percentages, mixed Latin text, IPv4 and times. |
| Interaction | Kivy touch dispatch selected Persian on first use and toggled both directions in Settings. Reopening the store retained the selection. Reflected menu and keypad hit targets worked. Switching from pause preserved positions, control zones and camera origin. |
| Save upgrade | The store extracted from 1.0.0 created a test profile and backup. The extracted 1.0.1 store retained 981 XP, all six badges, history, loadout, counters and settings through language selection, reload and restore. This exercised packaged Python code on Windows. |
| LAN | Two separate graphical loopback clients completed a match and started match 2 in each language pairing. With the English host, both recorded 1–0 at tick 533. With the Persian host, both recorded 1–0 at tick 554. Protocol tests also checked unchanged snapshot bytes across switches. |
| Simulation | The new 300-match seeded run matched every saved 1.0.0 tournament row. It took 10.035 seconds for 243,311 ticks with one draw. |

Ruff's F checks passed. The broader style scan reports 38 findings across the project, including import ordering, exception handling and style suggestions.

### Visual review

The [Persian](screenshots/fa/) and [English](screenshots/en/) folders contain 28 actual Kivy canvas exports each at 1280×720. The sets cover launch, menus, configuration, maps, tanks, garage, all Settings tabs, confirmation, statistics, history, nearby discovery and lobby, solo, shared, tutorial, pause, pickups, results and connected host and guest screens.

1. The first review found mirrored checkmarks, an orphaned line in the Persian controls instructions, and an incorrect discovery failure when no room was open on Windows. Corrected the icon orientation and help copy, preserved the keypad order, handled UDP resets and rechecked discovery and IP entry.
2. The next review led to a wider Persian mode selector, explicit win targets, better spacing for result labels, preserved ezafe and aligned HUD text within each player's side. Re-exported the scenes and inspected the final text, punctuation, map labels, percentages and connected client screens. Also checked Persian gameplay and menu at 1200×540.

The screenshots and LAN runs used desktop Kivy. Android installation, startup, cutouts, physical multitouch, device-specific text rendering and two phones on a real network remain unverified. No connected device or configured emulator was available. See the [APK checks](BUILD_REPORT.md).

## Historical 1.0.0 results

The final Windows run of `python -m pytest -q` passed **72 tests, 0 failures** in 6.96 seconds. A separate `python -m pytest -q -m "not graphics"` run passed 68 headless tests in 6.06 seconds with four graphics tests deselected. These counts overlap.

| Area | Evidence | Boundary |
| --- | --- | --- |
| Solo Battle | Live Kivy play, AI tournaments, all map routes and class abilities, rules, results, rematch and tutorial | Desktop only |
| Two Players | Four independent Kivy touch events, simultaneous motion and fire, keyboard mapping, release and focus recovery, shared HUD | Synthetic multitouch on Windows. Physical two-person ergonomics untested |
| Nearby | UDP discovery, manual IP navigation, TCP handshake, two independent Python processes, disconnect, reconnect, completed match and rematch | Same-machine loopback. No external Wi-Fi or Android hotspot test |
| Storage | Migration, corrupt current file recovery, manual backup and restore, profile persistence and abandonment | Private Android storage path untested on hardware |
| Packaging | ARM64 APK signature, alignment, permissions, metadata, media and archive integrity | See [build report](BUILD_REPORT.md) |

## Simulation and LAN

The suite covers swept collisions, reflections, deceleration, walls, crates, blast damage, cooldowns, mines, spawn safety, all six pickups and abilities, hazard warning, all four win conditions, timeouts and overtime. The map tests check symmetry, reachability and tank clearance, replaying the same commands through solo, shared and network serialization paths on all ten layouts. Creating and releasing 300 matches left no retained match, sampled bolt or tank objects in the weak-reference check. This does not measure native GL memory over long sessions.

The protocol tests reject incompatible versions, non-finite numbers, invalid control types, overlarge frames and injected score data. They drop, delay, duplicate and reorder decoded gameplay snapshots, then verify convergence. This tests application-level handling. Real radio packet loss and kernel TCP retransmission were not emulated.

Two full Kivy Windows processes ran an automated Foundry match using the actual lobby and HUD. Both recorded P2 winning 0–1 on tick 481 with six shots each, and both entered match 2. The graphical driver supplies bot commands to each local controller and allows both windows to continue input while unfocused. A separate two-process headless integration test interrupts the connection and checks session continuity, identical final tick, scores, winner, shots and rematch. Repeats uncovered stale test-bot state and a socket shutdown race. The test now refreshes the bot and explicitly sends firing commands. The transport drains pending TCP data on intentional exit. The ten-test LAN module passed five consecutive runs after this change. Two additional closure tests cover departures in both directions.

## Balance

The [final seeded tournament](docs/tournament.txt) covers every ordered pair of distinct classes on every map. Both bots used Veteran difficulty with a 45-second single-round classic duel. There were 300 completed matches, one simultaneous draw, two triggered stuck recoveries, and no simulation-limit exits. The 243,311 fixed ticks took 9.915 seconds headless. Each class appeared 100 times.

| Phantom | Titan | Viper | Sentinel | Nova | Mirage |
| --- | --- | --- | --- | --- | --- |
| 51 wins | 49 wins | 56 wins | 49 wins | 50 wins | 44 wins |

The first full tournament ranged from 17 wins for Viper to 69 for Nova. Revisions adjusted attack timing, mobility-related shot speed, health and damage. Results from these bots do not establish competitive balance between human players. In each log row, the class pair is zero-based in the table order. Scores, elapsed play seconds, damage and escape counts follow.

## Rendering and visual checks

Captured actual Kivy scenes using OpenGL canvas export with an isolated QA profile. Examined the [main menu](screenshots/menu.png), [showroom](screenshots/tanks.png), [map picker](screenshots/arenas.png), [garage](screenshots/garage.png), [solo](screenshots/solo.png), [shared](screenshots/shared.png), [connected lobby](screenshots/room-ready.png), [LAN play](screenshots/nearby-match.png), [results](screenshots/results.png), [settings](screenshots/settings.png), tutorial, stats and setup. These are desktop captures. No Android screenshots were taken.

1. Initial inspection showed touch pads overlapping outer combat lanes, a line crossing the result title, and a blank arena selection screen. Changed world scaling, moved control pads into side space, removed the line, and baked small map previews to avoid loading ten full textures.
2. Wide captures showed the picker was still blank. Separated the navigation action from the rendering method it had shadowed. Added a dispatch regression test, input labels and aim cooldown feedback, and adjusted HUD spacing. Verified the corrected screen and clear playfield.
3. Added faction base numbers and environment-specific surface markings. Rechecked actual shared gameplay at 1280×720, 1080×540, 1170×540 and 1200×540. The latter three represent 18:9, 19.5:9 and 20:9.

## Measured performance

Windows, NVIDIA GeForce RTX 3050, OpenGL 4.6, 1280×720. The benchmark drove live play with two bots, muted audio and a one-second warmup before each approximately seven-second sample. It records Kivy frame callback intervals, not GPU presentation times.

| Cap | Mean FPS | 95th percentile frame interval | Intervals |
| --- | --- | --- | --- |
| 60 | 59.99 | 17.30 ms | 420 |
| 30 | 29.98 | 43.46 ms | 209 |

Frame pacing at 30 FPS varied more than the mean implies. These short desktop runs establish no Android throughput or battery-life guarantee. Use the commands in the [README](README.md) to repeat the checks.

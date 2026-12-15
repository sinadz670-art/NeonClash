# NEON CLASH verification

## Results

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


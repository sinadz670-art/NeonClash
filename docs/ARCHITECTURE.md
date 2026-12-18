# Architecture

## Simulation

The app drives Match.step at 60 Hz through a bounded accumulator. A slow frame contributes up to 120 ms. A lower display cap does not change simulation speed. Commands carry two analog vectors and three action bits. Match owns clocks, collisions, scores and transient events. Countdown, live play, round intermission and results are distinct phases. The simulation has no UI or socket imports.

- content.py defines balance data, the ten rotationally symmetric layouts, pads and environmental zones. A 1000 by 520 world maps to a single shared camera.
- physics.py resolves tank motion one axis at a time. Projectiles test their swept segment against expanded obstacle rectangles and player circles. The first hit wins. Reflections consume the remaining fraction of the step. Tiny arenas use direct box lists with segment bounds rejection instead of a dynamic spatial tree.
- ai.py caches navigation grids by obstacle tuple, so broken crates change the route graph. Bots plan using A*, visibility shortcuts, projected threats, cover and pickup utility, last known enemy positions, edge reflections and timed escape goals. Reaction delays, input magnitude, targeting error, lead and choices vary by level. All participants use the same class table.
- controls.py captures touch IDs per pad until release. Focus loss and transitions clear held actions. Keyboard and mouse produce the same commands.

## Presentation

main.py configures Kivy before importing the app. GameView coordinates navigation, local input, lifecycle, storage and the fixed-step loop. menus.py and panels.py supply screen drawing and hit regions. arena.py draws the playfield, HUD and a pool of 180 reusable particles. draw.py caches local textures and text behind canvas primitives. No per-object widget tree is created. Static surfaces use baked textures and separate lightweight previews. The logical 1280 by 720 frame is scaled inside available space with extra width reserved for controls and Android cutout insets when available. Reduced motion disables shake and selected animations.

audio.py uses SDL2 sound playback, volume groups, rate limiting and an Android focus listener. tools/sound.py synthesizes the bundled tracks and effects. The local profile is a validated schema 2 JSON file. store.py migrates schema 1 XP, writes through a flushed sibling file with os.replace, and retains a previous-good copy. Restore and backup operate in the same private directory. Earned cosmetics and achievement status are derived from XP and counters.

## Localization

Both catalogs in [assets/locales](../assets/locales) store logical UTF-8 strings. Use the same key and named arguments in both files. Language-specific numeric formatting is allowed. Lookup falls back to English, then the key. The localization tests compare key sets, reject duplicate keys, exercise substitutions, inspect literal calls and enumerate indexed content. Menu entries, HUD labels and LAN status codes resolve at draw time.

The game uses SDL2. Kivy documents [Pango-only direction support](https://kivy.org/doc/stable/api-kivy.core.text.html#kivy.core.text.LabelBase.base_direction). The UI wraps logical lines by measured texture width, shapes Persian with Arabic Reshaper, then applies python-bidi to each line. Temporary LTR markers preserve technical tokens and numbers. Persian uses local Vazirmatn Medium and Bold, including the joined forms needed by the SDL2 renderer. The ZIP importer reads the three local wheels directly.

Each draw selects the current profile language. Only Persian menus reflect the canvas and corresponding hit regions. Text, logos, checkmarks, keypad order, preview maps and thumbnails keep their orientation. Play uses the original world transform and touch layout. The HUD positions text within each player's existing region.

Schema 2 adds an optional language value of en or fa. An absent or unknown choice opens the selector after the splash. Resetting controls and restoring a backup keep the current choice. The host and guest exchange the same version 1 numeric IDs and state arrays as before. Neither the language nor the displayed names enter the network stream.

## Nearby protocol 1

lan.py owns UDP and TCP sockets on a worker thread and passes messages through bounded queues. A discovery probe asks for available hosts. TCP uses NODELAY and newline-delimited UTF-8 JSON with a 16 KiB frame limit. The initial handshake exchanges protocol version, a host session identifier and a guest-generated random reconnect key. Subsequent envelopes carry session, sequence, timestamp, echo and payload. Heartbeats continue during quiet periods. A 100-frame-per-second limit, sequence checks, socket deadlines and validation bound inbound work. The key prevents accidental session replacement during a dropped connection. It provides no encryption or protection against a network observer.

wire.py converts typed records to compact arrays and validates input ranges, flags, identifiers, counts and snapshots. room.py carries lobby configuration, a match serial and readiness. The guest transmits sequenced commands. The host alone advances Match and publishes snapshots at about 30 Hz. The guest corrects its presentation from snapshots and unacknowledged movement, smoothing small position differences and snapping large ones. Damage and results are never predicted. Position prediction omits acceleration and dash physics. TCP trades occasional head-of-line delay for a simple reliable two-player stream. Old snapshots can be skipped because the next one contains full state.

Network services are constructed only by Nearby actions. Explicit departure closes the link. Backgrounding clears controls and interrupts the session for reconnection. Long process suspension, IP changes and app termination may require a new room.

## REFORGED boundaries

Match.teams maps stable player IDs to team IDs. Area damage and AI query opponents. Bot selects an immutable Tactic from the seed. Match.uses survives rounds. Room sends cumulative counts in a trailing protocol-1 event so a later snapshot repairs lost effects. Translated strings never enter decisions or packets. Command inputs still cross the simulation boundary at fixed steps.

Store keeps schema 2 with optional recent and layouts fields. Existing quality values 0 and 1 retain Low and High. Value 2 selects Medium. Controls validates custom positions each layout and mirrors shared pads. The editor uses physical axes even in Persian. See [roadmap](ROADMAP.md) for remaining two-player boundaries.

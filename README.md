# NEON CLASH 1.0.0

A landscape, offline tank duel for ARM64 Android and Windows. Play a bot, share one touchscreen, or host a nearby match over Wi-Fi. No accounts, ads, analytics or internet services are used in play.

![Main menu](screenshots/menu.png)

## Play on Android

Use the separately delivered `dist/neonclash-1.0.0-arm64-v8a-debug.apk` on an ARM64 device running Android 7.0 or later. This is a debug-signed build. Transfer it to the phone and open it with the Android package installer, or use ADB on an authorized test device.

```powershell
adb install -r .\dist\neonclash-1.0.0-arm64-v8a-debug.apk
adb shell am start -n games.aftergrid.neonclash/org.kivy.android.PythonActivity
```

No phone or emulator was available during this build. See [build verification](BUILD_REPORT.md) before distributing.

## Play on Windows

From this project folder, double-click **launch.cmd** or run the following command.

```powershell
.\launch.cmd
```

The launcher uses Python 3.14 and a project-local virtual environment. First-time dependency installation on a clean computer needs access to PyPI. In the prepared workspace you can also run `.\.venv\Scripts\python.exe main.py` directly. A second desktop profile is available with `.\launch.cmd guest`.

| Action | P1 or local LAN player | P2 on the same keyboard |
| --- | --- | --- |
| Drive | WASD | Arrow keys |
| Aim and fire | Hold left mouse over the arena | Hold I J K L |
| Assisted fire | Space | Enter |
| Class ability | E | Shift |
| Mine | Q | / |
| Pause or back | Esc | Esc |

On a phone, drag the movement pad and aim independently. Dragging the reticle fires continuously. Holding its center uses assisted aim when enabled. The lightning icon activates the class ability. The smaller spiked circle drops a mine. In Two Players, each end of the phone has its own pads. The face-to-face option swaps the right-side pad positions. If touch input feels cramped, adjust joystick size, sensitivity and dead zone under Settings. Start with **How to Play** for a guided exercise.

## Build a duel

Select **Solo Battle**, **Two Players**, or **Nearby**. Tap a setting to cycle its values. In Solo choose Rookie, Skilled, Veteran or Nightmare. Use Change to choose a map, or select Random Arena. Pick a tank and start. In shared play the second player confirms a separate tank.

| Rule | Win condition |
| --- | --- |
| Classic Duel | Win the round by knockout or higher remaining health percentage. |
| Timed Battle | Score more knockouts before the timer ends. Defeated tanks respawn. |
| Survival Duel | Win rounds while the safe area shrinks. The outer area deals damage. |
| Capture the Flag | Reach the enemy base and return to your own. A knockout returns the carried flag. |

Best of 3, 5 and 7 correspond to targets of 2, 3 and 4 round victories. Other targets range from 1 to 10. Timed play has no score cap. Tied clocks enter 15 seconds of overtime. Rounds and matches can end in draws. Protection after spawning ends early when you fire. Orange crates break under fire. Ice slows steering and amber hazard warnings precede hot zones.

| Tank | Specialty | Ability |
| --- | --- | --- |
| Phantom | Fast flanking | Dash |
| Titan | High armor | Bulwark |
| Viper | Rapid shots | Overdrive |
| Sentinel | Long-range energy | Rail charge |
| Nova | Explosive splash | Shockwave |
| Mirage | Multi-bounce shots | Cloak |

Repair restores armor immediately. Speed, damage, shielding, recharge and camouflage share one temporary slot. A new timed item replaces the previous one. Shooting breaks camouflage.

## Progress and privacy

All classes and arenas are available immediately. Earn XP in completed matches to open 18 paint choices and cosmetic trails and shots. Each 150 XP adds a level. Garage shows the XP needed before equipping. Statistics includes mode totals, six achievements and recent results. Shared-device progression belongs to P1. Nearby devices each record their own results.

Settings → Save data keeps one optional local backup in the app’s private folder. Restoring replaces the current profile. Uninstalling or clearing app data removes the profile and backup. No broad storage access is required.

## Development

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest -q -m "not graphics"
.\.venv\Scripts\python.exe -m tools.tournament 300
.\.venv\Scripts\python.exe -m tools.lan_check
.\.venv\Scripts\python.exe -m tools.capture
.\.venv\Scripts\python.exe -m tools.benchmark
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\tools\build-android.ps1
```

The last command requires Docker Desktop running Linux containers on WSL2. It uses an isolated Ubuntu build container and writes the APK to dist. The Android SDK setup accepts SDK package licenses. See [build details](BUILD_REPORT.md). Optional regeneration of the procedural artwork and PCM audio uses `pip install -r requirements-art.txt`, `python -m tools.art` and `python -m tools.sound`. The artwork and audio are already bundled.

[Multiplayer guide](docs/MULTIPLAYER.md) · [Architecture](docs/ARCHITECTURE.md) · [Screenshots](screenshots/) · [Test results](TEST_REPORT.md) · [Notices](THIRD_PARTY_NOTICES.md) · [Changes](CHANGELOG.md)


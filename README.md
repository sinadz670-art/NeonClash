# NEON CLASH 1.1.0 — REFORGED

A landscape, offline tank duel for ARM64 Android and Windows. Play a bot, share one touchscreen, or host a nearby match over Wi-Fi. No accounts, ads, analytics or internet services are used in play.

![English menu](screenshots/reforged/en/menu.png)
![منوی فارسی](screenshots/reforged/fa/menu.png)

## Language · زبان بازی

A profile without a saved language prompts for **English** or **فارسی**. Upgrading from 1.0.1 preserves that choice. The middle button on the bottom row of every Settings tab switches immediately and saves your choice. You can also switch from a paused match. The pause menu includes a power-up guide.

در اولین اجرا، زبان بازی را انتخاب کنید. برای تغییر زبان در هر زمان، به تنظیمات بروید و روی دکمهٔ وسط ردیف پایین بزنید. انتخاب شما ذخیره می‌شود. در منوی توقف بازی، راهنمای تقویت‌کننده‌ها را هم می‌بینید.

برای به‌روزرسانی، نسخهٔ جدید را روی نسخهٔ قبلی نصب کنید. حذف بازی یا پاک کردن داده‌های آن، پیشرفت و نسخهٔ پشتیبان شما را هم حذف می‌کند.

English and Persian players can share a LAN room. Each device displays its own language. Map geometry, pad placement and movement stay the same.

[English captures](screenshots/reforged/en/) · [تصاویر فارسی](screenshots/reforged/fa/) · [APK checksums](dist/android.sha256)

## Play on Android

Use the separately delivered `dist/neonclash-1.1.0-arm64-v8a-debug.apk` on an ARM64 device running Android 7.0 or later. This is a debug-signed build. Transfer it to the phone and open it with the Android package installer, or use ADB on an authorized test device.

```powershell
adb install -r .\dist\neonclash-1.1.0-arm64-v8a-debug.apk
adb shell am start -n games.aftergrid.neonclash/org.kivy.android.PythonActivity
```

For the supplied 1.0.0 and 1.0.1 APKs, install over the existing app to keep progress. All three builds have the same package ID and debug signer. Avoid uninstalling or clearing data. No phone or emulator was available during this build. See [build verification](BUILD_REPORT.md) before distributing.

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

## REFORGED controls

**Quick Battle** starts a solo duel with your equipped vehicle, current rules, arena and difficulty. Arena, shuffle, difficulty and the last confirmed mode survive a restart. The gold ticks on tank selection compare against your equipped tank. Garage paint remains cosmetic.

Use **Settings → Advanced → Edit controls**. Choose Solo and Nearby or Same device, drag a pad, then tap Done. A shared pad moves its opposite partner. Invalid locations are rejected. An incompatible saved layout falls back to the preset until the size or orientation fits again. Left-handed mode exchanges the solo or LAN controls. Floating movement recenters near the move pad. Turn Fire while aiming off to aim with the stick and fire once on release when the weapon is ready. Holding center requires assist for targeting. Keyboard and mouse still fire normally.

در تنظیمات، بخش «پیشرفته» را باز کنید و «چیدمان کنترل‌ها» را بزنید. برای بازی دونفره روی یک گوشی، جابه‌جایی هر دکمه، دکمهٔ بازیکن مقابل را هم جابه‌جا می‌کند. اگر «شلیک هنگام نشانه‌گیری» خاموش باشد، با رها کردن دسته شلیک می‌کنید. برای تمرین، از صفحهٔ تنظیم نبرد دونفره «تمرین دونفره» را انتخاب کنید.

[Visual comparisons](screenshots/reforged/compare/) · [Performance](PERFORMANCE_REPORT.md) · [Balance](BALANCE_REPORT.md) · [Device checklist](ANDROID_MANUAL_TEST_CHECKLIST.md) · [Roadmap](docs/ROADMAP.md)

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

Settings → Save data keeps one optional local backup in the app’s private folder. Restoring replaces progress and gameplay settings while keeping the active language. Uninstalling or clearing app data removes the profile and backup. No broad storage access is required.

## Development

Use Python 3.14. Install the test requirements in the local virtual environment. The Persian fonts, pure Python text libraries and their licenses are already bundled. See [the localization architecture](docs/ARCHITECTURE.md#localization) for catalog and direction handling.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest -q -m "not graphics"
.\.venv\Scripts\python.exe -m tools.tournament 600
.\.venv\Scripts\python.exe -m tools.lan_check
$env:REVERSE_LAN = "1"
.\.venv\Scripts\python.exe -m tools.lan_check
Remove-Item Env:REVERSE_LAN
foreach ($code in "en", "fa") {
    $env:NEON_LANG = $code
    .\.venv\Scripts\python.exe -m tools.capture
}
.\.venv\Scripts\python.exe -m tools.benchmark
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\tools\build-android.ps1
```

The last command requires Docker Desktop running Linux containers on WSL2. It uses an isolated Ubuntu build container and writes the APK to dist. The Android SDK setup accepts SDK package licenses. See [build details](BUILD_REPORT.md). Optional regeneration of the procedural artwork and PCM audio uses `pip install -r requirements-art.txt`, `python -m tools.art` and `python -m tools.sound`. The artwork and audio are already bundled.

[Multiplayer guide](docs/MULTIPLAYER.md) · [Architecture](docs/ARCHITECTURE.md) · [Screenshots](screenshots/) · [Test results](TEST_REPORT.md) · [Notices](THIRD_PARTY_NOTICES.md) · [Changes](CHANGELOG.md)


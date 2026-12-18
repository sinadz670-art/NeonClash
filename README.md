<p align="center"><img src="assets/logo.png" width="370" alt="NEON CLASH"></p>

<h1 align="center">NEON CLASH · REFORGED</h1>
<p align="center"><strong>Offline tank duels for Android and Windows</strong><br>Python + Kivy · English and فارسی · v1.1.0</p>

<p align="center"><a href="https://github.com/sinadz670-art/NeonClash/releases/download/v1.1.0/neonclash-1.1.0-arm64-v8a-debug.apk"><strong>Download Android APK</strong></a> · <a href="https://github.com/sinadz670-art/NeonClash/releases/download/v1.1.0/reforged-preview.mp4">Gameplay video</a> · <a href="https://github.com/sinadz670-art/NeonClash/releases">All releases</a> · <a href="#persian">راهنمای فارسی</a></p>

![Combat on the Foundry floor](screenshots/reforged/en/impact.png)

Bank a shot around cover, dash past a mine, or break through a crate to reach the enemy flag. NEON CLASH is a top-down arcade game with independent movement and aiming. Each duel runs locally without accounts, ads, analytics or online services.

## Choose a battle

| Configuration | How to play |
| --- | --- |
| Solo Battle | Start with Quick Battle or pick a tank, arena and bot difficulty. Four levels range from Rookie to Nightmare. |
| Two Players | Share a landscape touchscreen. Each player controls one end. Start with **Practice together** to learn movement, firing and abilities. |
| Nearby | Connect two devices over local Wi-Fi or a hotspot. Each player can use a different language. |

| Vehicle hangar | Shared touchscreen |
| --- | --- |
| ![Garage](screenshots/reforged/en/garage.png) | ![Two players](screenshots/reforged/en/shared.png) |

[Watch 35.7 seconds of gameplay without audio](https://github.com/sinadz670-art/NeonClash/releases/download/v1.1.0/reforged-preview.mp4) · [English gallery](screenshots/reforged/en/) · [Persian gallery](screenshots/reforged/fa/) · [Before and after](screenshots/reforged/compare/)

## Play on Android

Install the [debug-signed APK](https://github.com/sinadz670-art/NeonClash/releases/download/v1.1.0/neonclash-1.1.0-arm64-v8a-debug.apk) on an ARM64 device running Android 7.0 or later. Check its SHA-256 against [the release checksums](https://github.com/sinadz670-art/NeonClash/releases/download/v1.1.0/SHA256SUMS.txt). Transfer it to the phone and open it with the Android package installer, or use ADB on an authorized test device.

```powershell
adb install -r .\dist\neonclash-1.1.0-arm64-v8a-debug.apk
adb shell am start -n games.aftergrid.neonclash/org.kivy.android.PythonActivity
```

To keep progress from the supplied 1.0.0 or 1.0.1 APK, install the update over the existing app. All three builds have the same package ID and debug signer. Avoid uninstalling or clearing data. No phone or emulator was available during this build. See [build verification](BUILD_REPORT.md) before distributing.

## Play on Windows

Extract the [source ZIP](https://github.com/sinadz670-art/NeonClash/releases/download/v1.1.0/neon-clash-1.1.0-source.zip) or clone this repository. From the project folder, double-click **launch.cmd** or run the following command.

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


[Visual comparisons](screenshots/reforged/compare/) · [Performance](PERFORMANCE_REPORT.md) · [Balance](BALANCE_REPORT.md) · [Device checklist](ANDROID_MANUAL_TEST_CHECKLIST.md) · [Roadmap](docs/ROADMAP.md)

## Rules and vehicles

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

## Arenas

All ten arenas are available from the start. Fight in Neon Core, Cyber Grid, The Foundry, Frost Circuit, Reactor Zero, Dust Protocol, Overgrowth, Orbital Station, Blacksite or The Labyrinth.

![Arena selection](screenshots/reforged/en/arenas.png)

## Offline multiplayer

1. Join the same Wi-Fi network or connect the second phone to a hotspot on the first.
2. On the host, open **Nearby → Create Room** and select rules, arena and tank.
3. On the guest, open **Nearby → Find Games**, select a tank and choose the room. If discovery is blocked, enter the host's local IPv4 address.
4. Both players tap **Ready**. The host starts the match. Check the lobby's median delay if play feels slow.

Use a trusted private network. Discovery uses UDP 41672 and gameplay uses TCP 41672. The host runs the simulation. The guest predicts local movement and interpolates snapshots. The transport is unencrypted. Keep these ports off the public internet. [Troubleshooting and reconnection](docs/MULTIPLAYER.md)

## Build and test

Python drives the fixed-step simulation. Kivy and SDL2 provide the OpenGL ES interface on Android. Bots combine A* navigation with tactical state decisions. Python sockets handle LAN play. Persian uses Vazirmatn, Arabic Reshaper and python-bidi. Pillow and NumPy generate procedural artwork and audio offline.

Install Python 3.14 on Windows. For ARM64 builds also start Docker Desktop with Linux containers on WSL2. The script provisions Buildozer and python-for-android, downloads SDK dependencies and accepts Android SDK licenses. Subsequent builds reuse the container. A new environment generates a different debug signer.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m tools.tournament 600
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\tools\build-android.ps1
.\.venv\Scripts\python.exe -m tools.verify_apk
```

[Build report](BUILD_REPORT.md) · [Architecture](docs/ARCHITECTURE.md) · [Tests](TEST_REPORT.md) · [Performance](PERFORMANCE_REPORT.md) · [Balance](BALANCE_REPORT.md) · [Changelog](CHANGELOG.md)

## Known limitations

The Windows suite passed 111 tests. English and Persian desktop clients completed four loopback games. The APK passed signature, alignment, archive and asset checks. No Android device was available for installation, hardware multitouch, thermal, audio-focus or hotspot tests. Desktop FPS does not establish phone performance. Viper led the bot tournament. Nova and Sentinel performed less well. See the [device checklist](ANDROID_MANUAL_TEST_CHECKLIST.md).

## Roadmap

| Version | Status | Focus |
| --- | --- | --- |
| 1.1.0 REFORGED | Released | Visuals, controls, combat, AI and local multiplayer |
| 1.2.0 INVASION | Planned | Co-op, waves and bosses |
| 1.3.0 ARSENAL | Planned | Equipment and weapon customization |
| 1.4.0 WARZONE | Planned | Dynamic arenas, map editing and local tournaments |
| 2.0.0 ASCENSION | Planned | Campaign and missions |

[Development roadmap](docs/ROADMAP.md)

## License

The project's original source code is available under the [MIT License](LICENSE). Third-party software, fonts and other bundled materials retain their own licenses. See [Third-party notices](THIRD_PARTY_NOTICES.md) for attribution and redistribution terms.

<a id="persian"></a>
<h2 dir="rtl">راهنمای فارسی</h2>

<p dir="rtl"><strong>نئون کلش</strong> یک بازی آفلاین نبرد تانک‌ها برای اندروید و ویندوز است. جهت حرکت و نشانه‌گیری را جداگانه کنترل می‌کنید. هر شش تانک و هر ده میدان از ابتدا در دسترس‌اند. بازی به حساب کاربری یا اینترنت نیاز ندارد.</p>

![نمای فارسی بازی](screenshots/reforged/fa/menu.png)

<p dir="rtl"><strong>نصب در اندروید</strong> — <a href="https://github.com/sinadz670-art/NeonClash/releases/download/v1.1.0/neonclash-1.1.0-arm64-v8a-debug.apk">دریافت نسخهٔ ۱٫۱٫۰</a> برای گوشی‌های ARM64 با اندروید ۷ یا بالاتر. این فایل با کلید آزمایشی امضا شده است. برای حفظ پیشرفت، بازی را روی نسخهٔ قبلی نصب کنید. حذف بازی، داده‌ها و پشتیبان محلی را هم پاک می‌کند.</p>

<p dir="rtl"><strong>اجرا در ویندوز</strong> — پایتون ۳٫۱۴ را نصب کنید، <a href="https://github.com/sinadz670-art/NeonClash/releases/download/v1.1.0/neon-clash-1.1.0-source.zip">کد منبع</a> را از حالت فشرده خارج کنید و فایل <code>launch.cmd</code> را اجرا کنید. در اولین اجرا ممکن است برای نصب وابستگی‌ها به اینترنت نیاز داشته باشید.</p>

<p dir="rtl"><strong>نبرد تک‌نفره</strong> — با «نبرد سریع» وارد بازی شوید یا تانک، میدان و درجهٔ سختی را انتخاب کنید. در گاراژ می‌توانید ظاهر تانک را تغییر دهید. امتیاز تجربه، آمار و دستاوردها روی دستگاه ذخیره می‌شوند.</p>

<p dir="rtl"><strong>دونفره روی یک گوشی</strong> — گوشی را افقی بگیرید. هر بازیکن از یک سمت صفحه بازی می‌کند. ابتدا «تمرین دونفره» را امتحان کنید. برای جابه‌جایی دکمه‌ها به «تنظیمات ← پیشرفته ← چیدمان کنترل‌ها» بروید.</p>

<p dir="rtl"><strong>دونفره روی دو گوشی</strong> — هر دو گوشی را به یک شبکهٔ وای‌فای یا نقطهٔ اتصال وصل کنید. یک نفر اتاق بسازد و دیگری وارد آن شود. اگر اتاق پیدا نشد، آدرس محلی میزبان را دستی وارد کنید. پس از اعلام آمادگی هر دو بازیکن، میزبان نبرد را شروع می‌کند. زبان هر گوشی مستقل است.</p>

<p dir="rtl">از تنظیمات می‌توانید زبان را بدون راه‌اندازی دوباره تغییر دهید و از پیشرفت خود پشتیبان بگیرید. نسخهٔ اندروید هنوز روی گوشی واقعی آزمایش نشده است. امکانات نسخه‌های آینده در مرحلهٔ برنامه‌ریزی هستند.</p>

[تصاویر فارسی](screenshots/reforged/fa/) · [ویدیوی بازی](https://github.com/sinadz670-art/NeonClash/releases/download/v1.1.0/reforged-preview.mp4) · [مجوز کد منبع](LICENSE)

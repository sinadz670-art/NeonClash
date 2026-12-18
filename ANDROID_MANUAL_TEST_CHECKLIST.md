# ARM64 device checks still required

1. On a test handset, record model, Android release, RAM, refresh rate and display cutout. Use an authorized ADB connection. Confirm the package and debug signer before updating. Keep an existing profile intact.
2. On a clean test profile, install the supplied 1.0.0 or 1.0.1 APK. Save XP, cosmetics, achievements, match history, settings and a local backup. Photograph the values.
3. Run `adb install -r dist/neonclash-1.1.0-arm64-v8a-debug.apk`. Stop on any signing error. Never uninstall or clear data to bypass a mismatch. Compare records before and after restart and restore on the test profile.
4. Check first launch separately. Switch English and Persian from Settings and from pause. Check joining, half-spaces, IP, timer and percentages. Check both landscape rotations, camera cutout, gesture edges and Android Back.
5. Play Quick Battle, all four rules, each class, ten maps, both tutorials, Garage, Results and Rematch. Verify cooldowns and progression. Confirm practice grants no XP.
6. Exercise fixed and floating movement, drag/release fire, assisted and manual aim, left-handed layout, reset, invalid placements, saved layouts and different sensitivities. Hold four fingers simultaneously. Drag across the center and lift out of order.
7. Background during fire, switch apps, interrupt audio and lock/unlock. Resume with no held inputs. Check music, engine, effects, vibration and mute. Repeat while hosting and joining.
8. With two devices, reverse host languages. Try Wi-Fi and hotspot without WAN. Check discovery, manual IP, denied access, different networks, readiness, link median, interruption, reconnect, two results, rematch and a clean leave.
9. Sample real frame intervals and memory at both caps on Low, Medium and High. Repeat with particles, flash reduction, HUD scale and motion controls. Run a 30-minute session and check heat, battery, pauses and audio distortion. Record device-specific findings before wider use.

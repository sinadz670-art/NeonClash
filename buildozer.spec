[app]
title = NEON CLASH
package.name = neonclash
package.domain = games.aftergrid
source.dir = .
source.include_exts = py,png,ttf,wav,txt,json,md,whl
source.exclude_dirs = tests,tools,docs,dist,screenshots,bin,MobinaEdition
version = 1.1.0
requirements = python3==3.14.2,kivy==2.3.1,pyjnius
orientation = landscape
fullscreen = 1
icon.filename = assets/icon.png
presplash.filename = assets/splash.png
android.presplash_color = #080D16
android.permissions = INTERNET,VIBRATE
android.api = 36
android.minapi = 24
android.ndk = 28c
android.ndk_api = 24
android.archs = arm64-v8a
android.accept_sdk_license = True
android.skip_update = True
android.allow_backup = False
android.debug_artifact = apk
android.release_artifact = apk
p4a.branch = master
p4a.commit = 58d21141f17c889bf8585f5665921d72028f8831
[buildozer]
log_level = 2
warn_on_root = 0


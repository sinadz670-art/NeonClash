# NEON CLASH 1.1.0 notices

REFORGED adds original hangar artwork, vehicle detailing, arena lighting and PCM layers. The optional desktop video export used imageio-ffmpeg and FFmpeg. Neither the encoder nor the preview is included in the APK.

- The menu illustration was generated for NEON CLASH with OpenAI Imagegen. No third-party game assets, Kenney packs or joystick code were imported.
- The custom wordmark, icons, arena materials, vehicle layers and PCM music and sounds are project artwork. The deterministic artwork and audio generators live in tools.
- Oxanium by the Oxanium Project Authors (2019) is bundled in two static weights, 550 and 750. Source [Google Fonts](https://github.com/google/fonts/tree/main/ofl/oxanium). See [SIL Open Font License 1.1](assets/OFL.txt).
- [Kivy](https://github.com/kivy/kivy) is MIT licensed. [License](assets/KIVY-LICENSE.txt). Desktop uses Kivy 2.3.2. Android uses the 2.3.1 recipe.
- Android packaging uses [python-for-android](https://github.com/kivy/python-for-android), [PyJNIus](https://github.com/kivy/pyjnius) and [Buildozer](https://github.com/kivy/buildozer) under MIT terms. CPython is under the Python Software Foundation License. SDL2 and companion SDL libraries are distributed under zlib terms. See bundled license texts under assets.
- [Vazirmatn 33.003](https://github.com/rastikerdar/vazirmatn/tree/v33.003) by Saber Rastikerdar and contributors. The Medium and Bold TTF files are bundled unchanged under the [SIL Open Font License 1.1](assets/Vazirmatn-OFL.txt).
- The unmodified pure Python wheels in [assets/vendor](assets/vendor) include source and license files. [Arabic Reshaper 3.0.0](https://github.com/mpcabd/python-arabic-reshaper) and [six 1.17.0](https://github.com/benjaminp/six) are MIT licensed. [python-bidi 0.4.2](https://github.com/MeirKriheli/python-bidi) is licensed under LGPL v3 or later. See COPYING and COPYING.LESSER inside its wheel. To replace or modify the library, extract the wheel with a ZIP tool, edit the Python sources, repack the contents at the same path and rebuild as described in README.md.


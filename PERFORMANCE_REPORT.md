# Desktop performance · 18 December 2026

Windows, Python 3.14.4, Kivy 2.3.2, SDL2, 1280 × 720. The same tools.benchmark harness drove a timed solo match at each cap for eight seconds and excluded the first second. It samples intervals between updated Kivy frames, including scheduling delays. These are desktop observations, with no Android frame, thermal or battery data.

| Release | Cap | Intervals | Mean FPS | p95 ms |
| --- | ---: | ---: | ---: | ---: |
| 1.0.1 | 60 | 419 | 59.78 | 17.44 |
| 1.1.0 | 60 | 420 | 60.00 | 17.23 |
| 1.0.1 | 30 | 209 | 29.98 | 41.48 |
| 1.1.0 | 30 | 209 | 29.98 | 43.26 |

At 30 FPS, slow frames took 1.78 ms longer at p95. The small differences in these single runs may include host scheduling noise. Time from just before importing main through first scheduled canvas construction rose from 0.870 to 0.966 s. It excludes process startup and the remaining splash. The original process working set sampled during the benchmark was about 134.6 MiB.

## Repeated play

Run `python -m tools.soak` on Windows. The separate profile went through 30 menu-to-match cycles, all ten maps three times, with bots driving both sides. Each match ran for 20 simulated seconds. This accelerated run covered 600 simulated seconds and 6,000 frame calls. It does not measure continuous foreground FPS.

| Cycle | 0 | 1 | 10 | 20 | 30 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Working set, MiB | 99.4 | 133.0 | 175.4 | 180.8 | 181.9 |

The working set rose 1.1 MiB over the last ten cycles and stayed at 181.9 for the final four samples. That is consistent with cache warmup. Longer sessions still need device profiling. Frame construction adds work for lighting and larger sprites. The game retains two full map textures in its explicit cache, reuses 180 particle slots, bounds recent impacts at 18, and skips repeated offline pause redraws while unfocused. Low caps particle density and removes extra lights. Medium keeps selected lights. High adds ambient motes. No custom shader dependency or automatic quality switching.

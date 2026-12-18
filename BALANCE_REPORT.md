# REFORGED balance

Two runs of `python -m tools.tournament 600` covered the ten arenas, 30 ordered class pairings, and two seed sets. Each class appeared 200 times per run. Both bots used Veteran, pickups on, first to one point, 45-second Classic Duel clock. The initial sample used the new AI and movement before reload changes. It is not a 1.0.1 benchmark.

| Tank | Initial wins | Final wins | Final rate | Base reload in seconds |
| --- | ---: | ---: | ---: | --- |
| Phantom | 99 | 105 | 52.5% | 0.46 |
| Titan | 104 | 104 | 52% | 0.88 |
| Viper | 132 | 125 | 62.5% | 0.23 → 0.265 |
| Sentinel | 79 | 81 | 40.5% | 0.75 → 0.69 |
| Nova | 77 | 79 | 39.5% | 0.76 → 0.69 |
| Mirage | 109 | 106 | 53% | 0.44 |

Viper still leads, especially concerning given its sustained-fire ability. Nova and Sentinel remain weak in this short duel sample. No HP, damage, ability cooldown or pickup buffs were used to flatten the roster. All three reload adjustments apply equally to humans and bots. No class-specific difficulty bonuses.

The final run took 366,579 ticks in 14.222 desktop seconds. Live duration ranged from 2.73 to 18.67 seconds with median 6.665. Neither run drew. P1 won 300/600. P1 wins by arena ID 0–9 were 26, 36, 24, 28, 29, 36, 32, 30, 31 and 28 of 60 each. Map routes and spawns passed geometry tests. Keep the layouts for now. Foundry deserves more side-swapped trials.

Tests also cover reflections, swept shots, breakable walls, all six abilities, pickups and expiration, warning cycles, flag loss, timed respawn, overtime and all four rule types. The tournament did not isolate ability uptime, pickup utility, bank-shot frequency or defensive play. Map order and scripted tactics correlate with seeds. These observations cannot establish fairness in human play or generalize to every difficulty and rule set.

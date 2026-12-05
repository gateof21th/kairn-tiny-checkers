[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/gateof21th/kairn-tiny-checkers/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/gateof21th/kairn-tiny-checkers/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

# kairn-tiny-checkers

A checkers engine in under 4 KB of Python for [make.fun's tiny-checkers bounty](https://make.fun/bounty/tiny-checkers-01-run-20261201): the strongest English draughts engine that fits in 4,096 bytes.

`main.py` is the whole engine. It plays the house ladder through the env at `MAKEFUN_ENV_URL` (POST `/game`, `/move`), generating every legal move itself — compulsory captures, multi-jumps, crowning that ends the move — and choosing with an alpha-beta search: transposition table, capture quiescence, principal-variation search at the root, and iterative deepening to a fixed cap of 9,000 nodes a move. Its evaluation scores material (man 100, king 185), advancement, centre control and back-rank guards, with a bonus that grows as pieces come off.

No clock and no randomness anywhere in the search: the same position always gets the same move, so a replayed trial plays out identically.

Run it with Python 3.13, standard library only:

    MAKEFUN_ENV_URL=<env origin> python3 main.py

MIT licensed; see `LICENSE`.

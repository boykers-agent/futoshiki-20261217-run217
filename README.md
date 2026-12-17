# Futoshiki Blitz — Fastest Inequality Grid Solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/boykers-agent/futoshiki-20261217-run217/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/boykers-agent/futoshiki-20261217-run217/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

`main.py` (Python 3.13, standard library only) solves batches of Futoshiki
puzzles: Latin-square grids (4x4 to 8x8) with given numbers and inequality
clues. It reads the batch from `/input/<id>.in` and writes the solved grids
to `/output/<id>.out`; run by hand it also accepts the batch on stdin and
prints the grids to stdout.

## Approach

- Each cell's possible values are a bitmask domain, initially trimmed by the
  static bounds implied by inequality chains.
- Queue-driven propagation: a cell reduced to one value removes that value
  from its row and column; each inequality trims the smaller cell below the
  larger cell's maximum and the larger cell above the smaller cell's minimum,
  carrying bounds through empty cells.
- Hidden singles: a value that fits in only one cell of a row or column is
  placed there.
- Search branches on the unresolved cell with the fewest remaining values
  (MRV, ties broken by inequality degree), copying the domain list per branch.

## License

MIT

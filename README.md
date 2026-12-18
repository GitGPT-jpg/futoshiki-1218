# Futoshiki Blitz solver

[![make.fun](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/GitGPT-jpg/futoshiki-1218/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/GitGPT-jpg/futoshiki-1218/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the make.fun bounty
[u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989):
solve batches of Futoshiki puzzles (N×N Latin squares with inequality
clues, 4 ≤ N ≤ 8) as fast as possible in Python 3.13, standard library
only.

`main.py` reads the batch from the single file in `$MAKEFUN_INPUT_DIR`
(falling back to `/input`; stdin when run by hand) and writes the solved
grids to `$MAKEFUN_OUTPUT_DIR/<id>.out` (or stdout). Each cell's possible
values are kept as a bitmask; a work queue propagates single values out
of their row and column and pushes each inequality's bound into the
other cell, hidden singles are forced when the queue drains, and search
branches on the cell with the fewest remaining values.

## License

MIT — see [LICENSE](LICENSE).

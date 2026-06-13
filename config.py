N_BLOCKS = 6
MIN_SLOT = 1
MAX_SLOT = 7
CENTER = 4
GOAL = (CENTER,) * N_BLOCKS

INITIAL = (1, 2, 3, 1, 6, 5)

# Row i = effect of activating block (i+1) on every other block.
# +1: same direction, -1: opposite direction, 0: no effect.
# Diagonal is ignored (activated block always moves by definition).
COUPLING = [
    [ 0,  0, +1,  0,  0,  0],
    [-1,  0,  0,  0, +1,  0],
    [+1,  0,  0,  0, +1,  0],
    [-1,  0,  0,  0,  0,  0],
    [-1,  0, +1,  0,  0, -1],
    [ 0,  0, -1,  0,  0,  0],
]

"""Block-sliding puzzle solver.

6 blocks, each in one of 7 slots (1..7). Solve by moving all blocks to the
center slot (4). Each move slides one block one step left (-1) or right (+1).

Constraint 1 (coupling): activating a block drags other blocks in the same or
opposite direction, described by a signed 6x6 coupling matrix.

Constraint 2 (edges): no block may leave the [1, 7] range. Since an edge block
(slot 1 or 7) can only move toward the center, and this applies to dragged
blocks too, the rule reduces to: every resulting position must stay in [1, 7].

BFS over the (at most 7**6) states yields a minimum-length solution.
"""

from collections import deque

N_BLOCKS = 6
MIN_SLOT = 1
MAX_SLOT = 7
CENTER = 4
GOAL = (CENTER,) * N_BLOCKS


def apply_move(state, coupling, block, direction):
    """Apply a move and return the resulting state, or None if illegal.

    `state`     : tuple of N_BLOCKS slot positions (1-indexed blocks 0..5).
    `coupling`  : 6x6 matrix; coupling[i][j] in {-1, 0, +1} is how block j moves
                  when block i is activated, relative to block i's direction.
    `block`     : 0-indexed activated block.
    `direction` : +1 (right) or -1 (left).

    The activated block always moves by `direction`. The move is illegal (None)
    if any block would leave [MIN_SLOT, MAX_SLOT].
    """
    new = list(state)
    new[block] += direction
    for j in range(N_BLOCKS):
        if j == block:
            continue
        sign = coupling[block][j]
        if sign != 0:
            new[j] += sign * direction
    if all(MIN_SLOT <= p <= MAX_SLOT for p in new):
        return tuple(new)
    return None


def solve(initial, coupling, goal=GOAL):
    """Return the shortest list of (block, direction) moves from `initial` to
    `goal`, or None if no solution exists. Blocks in the returned moves are
    0-indexed."""
    initial = tuple(initial)
    if initial == goal:
        return []

    # Each visited state maps to (parent_state, move_taken_to_reach_it).
    visited = {initial: (None, None)}
    queue = deque([initial])

    while queue:
        state = queue.popleft()
        for block in range(N_BLOCKS):
            for direction in (-1, +1):
                nxt = apply_move(state, coupling, block, direction)
                if nxt is None or nxt in visited:
                    continue
                visited[nxt] = (state, (block, direction))
                if nxt == goal:
                    return _reconstruct(visited, goal)
                queue.append(nxt)

    return None


def _reconstruct(visited, goal):
    """Walk parent pointers back to the start to build the move list."""
    moves = []
    state = goal
    while True:
        parent, move = visited[state]
        if parent is None:
            break
        moves.append(move)
        state = parent
    moves.reverse()
    return moves


def render(state):
    """Return the 6x7 matrix for `state` as text: a 1 at each block's slot."""
    rows = []
    for pos in state:
        cells = ["1" if slot == pos else "0"
                 for slot in range(MIN_SLOT, MAX_SLOT + 1)]
        rows.append("  ".join(cells))
    return "\n".join(rows)


def print_solution(initial, coupling, moves):
    """Print the start configuration, then each move and the board after it."""
    initial = tuple(initial)
    print("C(0):")
    print(render(initial))
    print()

    if moves is None:
        print("No solution exists.")
        return
    if not moves:
        print("Already solved.")
        return

    state = initial
    for t, (block, direction) in enumerate(moves, start=1):
        state = apply_move(state, coupling, block, direction)
        label = "right" if direction == +1 else "left"
        print(f"Move {t}: block {block + 1} -> {label}")
        print(f"C({t}):")
        print(render(state))
        print()

    print(f"Solved in {len(moves)} moves.")


def _self_test():
    """Sanity checks from the prompt; raises AssertionError on failure."""
    # Block 1 drags block 2 (same) and block 6 (opposite).
    coupling = [
        [0, +1, 0, 0, 0, -1],
        [0,  0, 0, 0, 0,  0],
        [0,  0, 0, 0, 0,  0],
        [0,  0, 0, 0, 0,  0],
        [0,  0, 0, 0, 0,  0],
        [0,  0, 0, 0, 0,  0],
    ]
    # Moving block 1 right from C(0) must reproduce the prompt's C(1):
    # block 1: 1->2, block 2: 1->2 (same), block 6: 7->6 (opposite).
    assert apply_move((1, 1, 1, 7, 7, 7), coupling, 0, +1) == (2, 2, 1, 7, 7, 6)
    # A move pushing block 6 (at slot 7) further right is illegal.
    bad = [[0, 0, 0, 0, 0, +1]] + [[0] * 6 for _ in range(5)]
    assert apply_move((1, 1, 1, 7, 7, 7), bad, 0, +1) is None


def main():
    _self_test()

    initial = (1, 1, 1, 7, 7, 7)

    # SAMPLE coupling matrix -- replace with the puzzle's real relationships.
    # Row i = effect of activating block (i+1) on every block; +1 same, -1
    # opposite, 0 none. Diagonal is ignored (activated block always moves).
    coupling = [
        [0, +1,  0,  0,  0, -1],  # block 1 drags block 2 (same), block 6 (opp)
        [0,  0, +1,  0,  0,  0],  # block 2 drags block 3 (same)
        [0,  0,  0, +1,  0,  0],  # block 3 drags block 4 (same)
        [0,  0,  0,  0, +1,  0],  # block 4 drags block 5 (same)
        [0,  0,  0,  0,  0, +1],  # block 5 drags block 6 (same)
        [+1, 0,  0,  0,  0,  0],  # block 6 drags block 1 (same)
    ]

    moves = solve(initial, coupling)
    print_solution(initial, coupling, moves)


if __name__ == "__main__":
    main()

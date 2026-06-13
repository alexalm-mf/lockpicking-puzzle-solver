# Plan: Block-Sliding Puzzle Solver

## Context
We need an algorithm that solves a sliding-block puzzle. There are **6 blocks**, each occupying one of **7 slots** (1–7). A configuration `C(t)` records which slot each block is in. The puzzle is solved when **all 6 blocks reach the center slot (4)**.

Rules:
- Move one block one step to an adjacent slot (left = −1, right = +1) per move.
- **Constraint 1 (coupling):** activating a block also drags 1–3 other blocks, each in the *same* or *opposite* direction. Supplied as a signed coupling matrix.
- **Constraint 2 (edges):** a block at slot 1 or 7 can only move toward center. This applies to dragged blocks too — if any block (activated or coupled) would be pushed past an edge, the whole move is illegal. This reduces to: **every resulting position must stay within [1, 7]**.

The state space is at most 7⁶ ≈ 118k configurations, so a **breadth-first search (BFS)** is fast and guarantees the **minimum number of moves**. Outcome: a Python script that, given an initial configuration and coupling matrix, prints the shortest move sequence and the board after each move.

Decisions confirmed with the user: **Python**, **signed coupling matrix**, output **moves + matrices**.

## Representation
- **Slots:** 1-indexed, 1–7; center = 4. Blocks 1-indexed in the public API/printing; 0-indexed internally.
- **State:** a tuple of 6 ints `(p1, …, p6)`, each in `[1, 7]`. Goal = `(4, 4, 4, 4, 4, 4)`.
- **Coupling matrix:** `6×6` list of lists. `coupling[i][j] ∈ {-1, 0, +1}` = how block `j` moves **when block `i` is activated**, relative to block `i`'s direction (`+1` same, `-1` opposite, `0` no effect). The diagonal is ignored — the activated block always moves by its own direction. Rows = activated block, columns = affected block.
  - Example (block 1 drags block 2 same-direction, block 6 opposite): row 0 = `[0, +1, 0, 0, 0, -1]`.

## File layout
Single self-contained file: `solve.py` (no third-party dependencies).

## Implementation

### `apply_move(state, coupling, block, direction) -> tuple | None`
- Copy `state`; add `direction` to `state[block]`.
- For each `j != block` with `coupling[block][j] != 0`, add `coupling[block][j] * direction` to `state[j]`.
- Return the new state tuple if **all** positions are within `[1, 7]`, else `None` (illegal move — covers Constraint 2).

### `solve(initial, coupling, goal=(4,)*6) -> list[(block, direction)] | None`
- BFS from `initial`. Frontier queue of states; `visited` dict mapping state → `(parent_state, (block, direction))`.
- Expand each state over the 12 candidate moves (6 blocks × {−1, +1}), using `apply_move`; skip `None` and already-visited states.
- On reaching `goal`, reconstruct the move list by walking parents back to `initial`.
- Return `None` if the queue empties without reaching the goal (unsolvable).

### Display helpers
- `render(state) -> str`: build the 6×7 matrix (a `1` at each block's slot, `0` elsewhere) as text, matching the format in the prompt.
- `print_solution(initial, coupling, moves)`: print `C(0)`, then for each move print a line like `Move 3: block 1 → right` followed by the resulting matrix (`C(t)`), and finally the total move count. Direction labels: `+1 → "right"`, `-1 → "left"`.

### `main()` / `if __name__ == "__main__"`
- Define the example `initial = (1, 1, 1, 7, 7, 7)` and a clearly-marked **sample** coupling matrix (with block 1's row from the prompt) that the user replaces with the real one.
- Call `solve`, then `print_solution`, or report "No solution exists" if `None`.

## Verification
- Run `python3 solve.py` and confirm it prints `C(0)`, a sequence of moves with matrices, and ends at all-4s.
- **Single-move sanity check:** with the prompt's coupling for block 1, calling `apply_move((1,1,1,7,7,7), coupling, block=0, direction=+1)` must yield `(2, 2, 1, 7, 7, 1)` — i.e. block 1→2, block 2→2 (same), block 6→6 (opposite), matching the prompt's `C(1)`. Add this as a small assertion or inline test.
- **Edge/illegal check:** a move that would push any block below 1 or above 7 returns `None` (e.g. activating a block at slot 7 in a direction that drags an edge block outward).
- **Optimality:** BFS guarantees the returned path is of minimum length; spot-check that no shorter sequence reaches the goal for the sample.

## Notes / assumptions
- Multiple blocks may share a slot (no collision constraint) — confirmed by the prompt's `C(1)`, where blocks 1 & 2 both sit at slot 2.
- The coupling matrix is taken as given; asymmetric couplings are fully supported (row `i` is independent of row `j`).
- The real coupling matrix must be filled in by the user for an actual solve; the script ships with a sample so it runs out of the box.

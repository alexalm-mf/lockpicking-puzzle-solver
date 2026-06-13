# Block-Sliding Puzzle Solver

## Problem
There are **6 blocks**, each occupying one of **7 slots** (1–7). A configuration records which slot each block is in. The puzzle is solved when **all 6 blocks reach the center slot (4)**.

Rules:
- Move one block one step to an adjacent slot (left = −1, right = +1) per move.
- **Constraint 1 (coupling):** activating a block also drags 1–3 other blocks, each in the *same* or *opposite* direction. Supplied as a signed coupling matrix.
- **Constraint 2 (edges):** a block at slot 1 or 7 can only move toward center. This applies to dragged blocks too — if any block (activated or coupled) would be pushed past an edge, the whole move is illegal. This reduces to: **every resulting position must stay within [1, 7]**.

The state space is at most 7⁶ ≈ 118k configurations, so a **breadth-first search (BFS)** is fast and guarantees the **minimum number of moves**.

## Representation
- **Slots:** 1-indexed, 1–7; center = 4. Blocks 1-indexed in the public API/printing; 0-indexed internally.
- **State:** a tuple of 6 ints `(p1, …, p6)`, each in `[1, 7]`. Goal = `(4, 4, 4, 4, 4, 4)`.
- **Coupling matrix:** `6×6` list of lists. `coupling[i][j] ∈ {-1, 0, +1}` = how block `j` moves **when block `i` is activated**, relative to block `i`'s direction (`+1` same, `-1` opposite, `0` no effect). The diagonal is ignored — the activated block always moves by its own direction. Rows = activated block, columns = affected block.

## Implementation (`solve.py`)
- `apply_move(state, coupling, block, direction)` → new state tuple, or `None` if any position would leave `[1, 7]`.
- `solve(initial, coupling, goal)` → BFS, returns the shortest list of `(block, direction)` moves, or `None` if unsolvable.
- `render(state)` / `print_solution(...)` → print the 6×7 matrix after each move in the prompt's format.
- `main()` → example `initial = (1,1,1,7,7,7)` + a sample coupling matrix (block 1's row from the prompt) to replace with the real one.

## Verification
- `apply_move((1,1,1,7,7,7), coupling, block=0, direction=+1)` must yield `(2,2,1,7,7,1)` (the prompt's `C(1)`).
- Illegal moves (any block pushed outside `[1,7]`) return `None`.
- BFS guarantees minimum-length solutions.

# Solver Algorithm Diagram

The solver uses **Breadth-First Search (BFS)** over the space of all possible
block configurations to find the **shortest** sequence of moves.

```
INITIAL STATE
(e.g. blocks at slots 1,2,3,1,6,5)
        │
        ▼
┌───────────────────┐
│  Already at GOAL? │──── YES ──► return [] (0 moves)
└───────────────────┘
        │ NO
        ▼
  Push to queue,
  mark visited
        │
        ▼
╔══════════════════════════════════════════╗
║  BFS LOOP (process next state in queue)  ║
╚══════════════════════════════════════════╝
        │
        ▼
┌───────────────────────────┐
│  Pop state from queue     │◄──────────────────────┐
└───────────────────────────┘                       │
        │                                           │
        ▼                                           │
  For each block (1..6)                             │
  × each direction (◄ left, ► right)                │
  = up to 12 candidate moves                        │
        │                                           │
        ▼                                           │
┌────────────────────────────────────────┐          │
│          apply_move()                  │          │
│                                        │          │
│  1. Move activated block ±1            │          │
│  2. Drag coupled blocks via matrix     │          │
│     coupling[i][j] ∈ {-1, 0, +1}      │          │
│     • +1 → same direction as activated │          │
│     • -1 → opposite direction          │          │
│     •  0 → not affected                │          │
│  3. Check all positions stay in [1,7]  │          │
└────────────────────────────────────────┘          │
        │                                           │
        ├──── ILLEGAL (out of bounds) ──► skip      │
        │                                           │
        ▼                                           │
┌──────────────────────┐                            │
│  Already visited?    │──── YES ──► skip           │
└──────────────────────┘                            │
        │ NO                                        │
        ▼                                           │
  Record parent + move                              │
  in visited dict                                   │
        │                                           │
        ├──── Is GOAL state? ──► _reconstruct() ──► return moves
        │                                           │
        └──── Push to queue ─────────────────────────┘


_reconstruct(): walk parent pointers from GOAL back to INITIAL,
                reverse the list → shortest path of (block, direction) moves
```

## Pruning via the `visited` Dict

The `visited` dictionary is the pruning mechanism. It maps every seen state (a
tuple of 6 slot positions) to the `(parent_state, move)` that first reached it.

```python
visited = {initial: (None, None)}  # seed with start state
...
if nxt is None or nxt in visited:  # ← prune check
    continue
visited[nxt] = (state, (block, direction))  # mark before queuing
```

Many different move sequences can reach the same physical configuration. Without
pruning, BFS would re-explore that configuration from every path that leads to
it, exponentially blowing up the work. Recording a state in `visited` the first
time it is reached discards all later, longer paths to it.

Because BFS processes states in order of increasing depth, the first arrival is
always via the shortest path — so pruning duplicates is both safe and correct.

`visited` serves double duty: it is the prune filter *and* the parent-pointer
chain that `_reconstruct()` walks from goal back to start to recover the move
sequence.

## Key Properties

| Property | Detail |
|---|---|
| State space | Up to 7^6 = 117,649 configurations |
| Optimality | BFS guarantees minimum number of moves |
| Legality check | Every dragged block must stay in slots 1–7 |
| Coupling | 6×6 signed matrix; row i = effect of activating block i on all others |

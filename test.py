from solve import apply_move


def test_coupling_drag():
    coupling = [
        [0, +1, 0, 0, 0, -1],
        [0,  0, 0, 0, 0,  0],
        [0,  0, 0, 0, 0,  0],
        [0,  0, 0, 0, 0,  0],
        [0,  0, 0, 0, 0,  0],
        [0,  0, 0, 0, 0,  0],
    ]
    # Block 1 drags block 2 (same) and block 6 (opposite).
    # block 1: 1->2, block 2: 1->2 (same), block 6: 7->6 (opposite).
    assert apply_move((1, 1, 1, 7, 7, 7), coupling, 0, +1) == (2, 2, 1, 7, 7, 6)


def test_illegal_move():
    # A move pushing block 6 (at slot 7) further right is illegal.
    bad = [[0, 0, 0, 0, 0, +1]] + [[0] * 6 for _ in range(5)]
    assert apply_move((1, 1, 1, 7, 7, 7), bad, 0, +1) is None


if __name__ == "__main__":
    test_coupling_drag()
    test_illegal_move()
    print("All tests passed.")

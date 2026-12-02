# Checkers Engine

A Russian checkers (shashki) engine I wrote in Python, no libraries. You play against it in the terminal.

```text
 8     w     w     w     w
 7  w     w     w     w
 6     w     w     w     w
 5  .     .     .     .
 4     .     b     .     .
 3  b     .     b     b
 2     b     b     b     b
 1  b     b     b     b
    a  b  c  d  e  f  g  h

1: b6-a5
2: b6-c5
3: d6-c5
...
Your move (number or c3-d4): d6-c5
Depth: 8, Score: 10, Time: 0.47s, Nodes: 22,123, NPS: 47,000
Engine: b2-c3
```

## Rules

Russian rules: pawns capture backwards too, kings move any distance (flying kings), capturing is mandatory, a pawn that reaches the last row during a capture becomes a king and keeps capturing as a king. Captured pieces are removed only after the move is finished (turkish strike). 15 moves with only kings and no captures is a draw.

## How it works

- **Bitboards.** Each piece type is a 32-bit int (only dark squares). Moves are made with bit operations, and lookup tables for neighbours and diagonals are in `board.py`.
- **Minimax with alpha-beta pruning** (`alpha_beta.py`). Moves are sorted before searching: captures, promotions, center.
- **Iterative deepening.** The engine searches depth 1, 2, ... N. The best move from the previous depth is searched first, which gives a lot more cutoffs.
- **Transposition table with Zobrist hashing** (`zobrist_hash.py`). The hash is updated incrementally after each move. Entries store the remaining depth and whether the value is exact or just a bound after a cutoff.
- **Captures at the leaves.** The search doesn't stop in the middle of an exchange, otherwise the evaluation is wrong (horizon effect).
- **Evaluation** (`evaluate.py`): material (pawn 100, king 300) + bonuses for advanced pawns, center and back row.

## Usage

```
python main.py
```

Choose a level (depth 4 / 8 / 10 / 12 or your own) and a side. You can also set up your own position (`wp c3`, `bk e5`...).

Depth 12 takes ~5-10 seconds per move on my laptop. It's Python, so ~50k nodes per second.

## Tests

```
python test_engine.py
```

Checks the board tables, the rules (backward captures, promotion during a capture, the king must continue capturing) and that the incremental hash is the same as the hash computed from scratch.

## Files

| File | What's inside |
|---|---|
| `main.py` | game loop, menu, input |
| `board.py` | lookup tables: moves, captures, diagonals |
| `move_generation.py` | move generator |
| `alpha_beta.py` | search |
| `evaluate.py` | position evaluation |
| `zobrist_hash.py` | hashing and transposition table |
| `notation.py` | squares like `c3`, printing the board |

## Ideas

- better evaluation (mobility, piece structure)
- opening book
- rewrite the move generator with pure bit shifts instead of tables, should be much faster

# Checkers Engine

Russian checkers engine I wrote in python without libraries, you play against it in the terminal.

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

Rules are russian: pawns capture backwards too, kings fly, capturing is mandatory, a pawn that reaches the last row during a capture becomes a king and keeps capturing. Captured pieces are removed only after the move (turkish strike). 15 moves with only kings and no captures is a draw.

How it works. Every piece type is a 32 bit int (bitboards, only dark squares), moves go through lookup tables in board.py. Search is minimax with alpha-beta, moves are sorted before (captures, promotions, center). Iterative deepening, so the best move from the previous depth is searched first and there are a lot more cutoffs. Transposition table with zobrist hashing, the hash is updated after each move and entries keep remaining depth and if the value is exact or just a bound. At the leaves it doesnt stop in the middle of an exchange (horizon effect). Evaluation is material (pawn 100, king 300) plus bonuses for advanced pawns, center and back row.

```
python main.py
```

Choose a level (depth 4 / 8 / 10 / 12 or your own) and a side, you can also set up your own position (`wp c3`, `bk e5`...). Depth 12 takes 5-10 sec per move on my laptop, its python so ~50k nodes per second.

`python test_engine.py` checks board tables, the rules (backward captures, promotion during capture, king must keep capturing) and that the incremental hash is the same as hash from scratch.

TODO: better evaluation (mobility, structure), opening book, move generator on pure bit shifts instead of tables

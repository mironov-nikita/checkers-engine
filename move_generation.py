from board import PAWNS_CAPTURES, BLACK_PAWNS_MOVES, WHITE_PAWNS_MOVES, DIAGONALS

WHITE_PROMOTION = (0, 1, 2, 3)
BLACK_PROMOTION = (28, 29, 30, 31)

# every move is a tuple (fr, to, captures, promoted)
# captures is a tuple of captured squares (empty for quiet moves)


def generate_moves(wp, bp, wk, bk, is_white_turn):
    # capturing is mandatory, so quiet moves are needed only if there are no captures
    captures = generate_captures(wp, bp, wk, bk, is_white_turn)
    if captures:
        return captures
    return generate_quiet_moves(wp, bp, wk, bk, is_white_turn)


def generate_quiet_moves(wp, bp, wk, bk, is_white_turn):
    moves_table = WHITE_PAWNS_MOVES if is_white_turn else BLACK_PAWNS_MOVES
    promotion = WHITE_PROMOTION if is_white_turn else BLACK_PROMOTION
    pawns = wp if is_white_turn else bp
    kings = wk if is_white_turn else bk
    all_pieces = wp | bp | wk | bk

    moves = []
    for fr in get_squares(pawns):
        for to in moves_table[fr]:
            if not (all_pieces >> to & 1):
                moves.append((fr, to, (), to in promotion))

    for fr in get_squares(kings):
        for diagonal in DIAGONALS[fr]:
            for to in diagonal:
                if all_pieces >> to & 1:
                    break
                moves.append((fr, to, (), False))
    return moves


def generate_captures(wp, bp, wk, bk, is_white_turn):
    opponent_pieces = (bp | bk) if is_white_turn else (wp | wk)
    promotion = WHITE_PROMOTION if is_white_turn else BLACK_PROMOTION

    # captured pieces stay on the board until the move is over (turkish strike rule),
    # so they still block the way, but the square we started from is free
    def capture_pawn_dfs(start, current, captured, occupied):
        results = []
        for taken_piece, landing in PAWNS_CAPTURES[current]:
            if taken_piece in captured:
                continue
            if (opponent_pieces >> taken_piece & 1) and not (occupied >> landing & 1):
                new_captured = captured + (taken_piece,)
                # a pawn that reaches the last row becomes a king and keeps capturing as a king
                if landing in promotion:
                    continuation = capture_king_dfs(start, landing, new_captured, occupied, True)
                else:
                    continuation = capture_pawn_dfs(start, landing, new_captured, occupied)

                if continuation:
                    results.extend(continuation)
                else:
                    results.append((start, landing, new_captured, landing in promotion))
        return results

    def capture_king_dfs(start, current, captured, occupied, promoted):
        results = []
        for diagonal in DIAGONALS[current]:
            for i, square in enumerate(diagonal):
                if not (occupied >> square & 1):
                    continue
                # first piece on the diagonal: we can take it only if it is an opponent's piece
                # that wasn't taken yet in this move
                if (opponent_pieces >> square & 1) and square not in captured:
                    new_captured = captured + (square,)
                    with_continuation = []
                    without_continuation = []
                    for landing in diagonal[i + 1:]:
                        if occupied >> landing & 1:
                            break
                        continuation = capture_king_dfs(start, landing, new_captured, occupied, promoted)
                        if continuation:
                            with_continuation.extend(continuation)
                        else:
                            without_continuation.append((start, landing, new_captured, promoted))
                    # if the capture can be continued from some landing squares, the king has to land there
                    results.extend(with_continuation or without_continuation)
                break
        return results

    all_pieces = wp | bp | wk | bk
    pawns = wp if is_white_turn else bp
    kings = wk if is_white_turn else bk

    captures = []
    for square in get_squares(kings):
        captures.extend(capture_king_dfs(square, square, (), all_pieces ^ (1 << square), False))
    for square in get_squares(pawns):
        captures.extend(capture_pawn_dfs(square, square, (), all_pieces ^ (1 << square)))

    # the same pieces can be taken in a different order and end up on the same square.
    # for the game it is the same move, so remove duplicates
    unique = {}
    for fr, to, captured, promoted in captures:
        unique.setdefault((fr, to, frozenset(captured)), (fr, to, captured, promoted))
    return list(unique.values())


def get_squares(pieces):
    while pieces:
        idx = pieces & -pieces
        yield idx.bit_length() - 1
        pieces ^= idx

# run: python test_engine.py  (or pytest)
import random

from move_generation import generate_moves
from alpha_beta import new_state, PIECES_HASH
from zobrist_hash import hash_position, update_hash
from notation import square, square_name, move_to_str

START = (0b11111111111100000000000000000000, 0b00000000000000000000111111111111, 0, 0)


def bits(*names):
    result = 0
    for name in names:
        result |= 1 << square(name)
    return result


def moves_as_str(wp, bp, wk, bk, is_white_turn):
    return sorted(move_to_str(m) for m in generate_moves(wp, bp, wk, bk, is_white_turn))


def test_board_tables():
    # board.py tables are written by hand, so check them against the real geometry
    from board import DIAGONALS, PAWNS_CAPTURES, BLACK_PAWNS_MOVES, WHITE_PAWNS_MOVES

    def idx(file, row):
        if 0 <= file < 8 and 0 <= row < 8:
            return row * 4 + (file - row % 2) // 2
        return None

    directions = [(-1, 1), (1, 1), (-1, -1), (1, -1)]  # same order as in DIAGONALS
    for i in range(32):
        row, k = divmod(i, 4)
        file = 2 * k + row % 2
        rays = []
        for df, dr in directions:
            ray, f, r = [], file + df, row + dr
            while idx(f, r) is not None:
                ray.append(idx(f, r))
                f, r = f + df, r + dr
            rays.append(ray)
        assert DIAGONALS[i] == rays, square_name(i)

        captures = [(idx(file + df, row + dr), idx(file + 2 * df, row + 2 * dr)) for df, dr in directions]
        captures = [c for c in captures if None not in c]
        assert sorted(PAWNS_CAPTURES[i]) == sorted(captures), square_name(i)

        assert sorted(BLACK_PAWNS_MOVES[i]) == sorted(x for x in (idx(file - 1, row + 1), idx(file + 1, row + 1)) if x is not None)
        assert sorted(WHITE_PAWNS_MOVES[i]) == sorted(x for x in (idx(file - 1, row - 1), idx(file + 1, row - 1)) if x is not None)


def test_start_position():
    assert len(generate_moves(*START, False)) == 7
    assert len(generate_moves(*START, True)) == 7


def test_capture_is_mandatory_and_pawn_captures_backward():
    # black pawn e5 can take d4 backward, other black pawn could just move, but capturing is mandatory
    wp, bp = bits('d4'), bits('e5', 'a1')
    assert moves_as_str(wp, bp, 0, 0, False) == ['e5:c3']


def test_pawn_becomes_king_during_capture_and_continues():
    # b6:d8 makes a king, and the king keeps capturing along d8-h4
    wp, bp = bits('c7', 'f6'), bits('b6')
    assert moves_as_str(wp, bp, 0, 0, False) == ['b6:g5', 'b6:h4']
    for move in generate_moves(wp, bp, 0, 0, False):
        assert move[3]  # promoted


def test_king_must_land_where_capture_continues():
    # king a1 takes c3; it can land on d4..h8, but only from d4 it can take e3 next
    wp, bk = bits('c3', 'e3'), bits('a1')
    assert moves_as_str(wp, 0, 0, bk, False) == ['a1:f2', 'a1:g1']


def test_captured_piece_blocks_the_king():
    # turkish strike: the king a1 takes c3 and lands on d4, takes f6... the piece on c3 is still on the board,
    # so the king can't jump over it again. checks that the generator doesn't hang or produce nonsense
    wp, bk = bits('c3', 'f6', 'f4'), bits('a1')
    for fr, to, captured, promoted in generate_moves(wp, 0, 0, bk, False):
        assert len(captured) == len(set(captured))


def test_incremental_hash_matches_full_hash():
    rng = random.Random(1)
    for _ in range(50):
        wp, bp, wk, bk = START
        white = False
        h = hash_position(wp, bp, wk, bk, PIECES_HASH, white)
        for _ in range(80):
            moves = generate_moves(wp, bp, wk, bk, white)
            if not moves:
                break
            move = rng.choice(moves)
            h = update_hash(move, wp, bp, white, PIECES_HASH, h)
            wp, bp, wk, bk = new_state(move, white, wp, bp, wk, bk)
            white = not white
            assert h == hash_position(wp, bp, wk, bk, PIECES_HASH, white)


if __name__ == '__main__':
    for name, fn in list(globals().items()):
        if name.startswith('test_'):
            fn()
            print('ok ', name)

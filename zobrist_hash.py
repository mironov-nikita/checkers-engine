import random

# transposition table entry flags
EXACT, LOWER, UPPER = 0, 1, 2


def get_rand_hash(seed=None):
    rng = random.Random(seed)
    table = {
        'wp': [rng.getrandbits(64) for _ in range(32)],
        'bp': [rng.getrandbits(64) for _ in range(32)],
        'wk': [rng.getrandbits(64) for _ in range(32)],
        'bk': [rng.getrandbits(64) for _ in range(32)],
        'white_to_move': rng.getrandbits(64),
    }
    return table


def hash_position(wp, bp, wk, bk, pieces_hash, is_white_turn):
    result_hash = 0
    for i in range(32):
        if wp >> i & 1:
            result_hash ^= pieces_hash['wp'][i]
        elif bp >> i & 1:
            result_hash ^= pieces_hash['bp'][i]
        elif wk >> i & 1:
            result_hash ^= pieces_hash['wk'][i]
        elif bk >> i & 1:
            result_hash ^= pieces_hash['bk'][i]
    if is_white_turn:
        result_hash ^= pieces_hash['white_to_move']
    return result_hash


def update_hash(move, wp, bp, is_white_turn, pieces_hash, pos_hash):
    # wp, bp and is_white_turn are from the position BEFORE the move
    fr, to, captures, promoted = move
    us, them = ('w', 'b') if is_white_turn else ('b', 'w')
    our_pawns = wp if is_white_turn else bp
    their_pawns = bp if is_white_turn else wp

    if our_pawns >> fr & 1:
        pos_hash ^= pieces_hash[us + 'p'][fr]
        pos_hash ^= pieces_hash[us + ('k' if promoted else 'p')][to]
    else:
        pos_hash ^= pieces_hash[us + 'k'][fr]
        pos_hash ^= pieces_hash[us + 'k'][to]

    for square in captures:
        if their_pawns >> square & 1:
            pos_hash ^= pieces_hash[them + 'p'][square]
        else:
            pos_hash ^= pieces_hash[them + 'k'][square]

    # side to move changes after every move
    return pos_hash ^ pieces_hash['white_to_move']


def store(table, pos_hash, depth_left, value, flag, best_move):
    # keep the entry that was searched deeper
    old = table.get(pos_hash)
    if old is None or depth_left >= old[0]:
        table[pos_hash] = (depth_left, value, flag, best_move)

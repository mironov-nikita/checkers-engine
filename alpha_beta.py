import time

from move_generation import generate_moves, generate_captures, WHITE_PROMOTION, BLACK_PROMOTION
from evaluate import evaluate_position, CENTER_BONUS
from zobrist_hash import get_rand_hash, hash_position, update_hash, store, EXACT, LOWER, UPPER

WIN = 100000000
INF = float('inf')

PIECES_HASH = get_rand_hash(42)
HASH_TABLE = {}
nodes_visited = 0


def new_state(move, is_white_turn, wp, bp, wk, bk):
    fr, to, captures, promoted = move

    def mirror_new_state(pawns, kings, opponent_pawns, opponent_kings, promotion):
        if pawns >> fr & 1:
            pawns ^= 1 << fr
            if to in promotion or promoted:
                kings ^= 1 << to
            else:
                pawns ^= 1 << to
        else:
            kings ^= 1 << fr
            kings ^= 1 << to

        for idx in captures:
            if opponent_pawns >> idx & 1:
                opponent_pawns ^= 1 << idx
            else:
                opponent_kings ^= 1 << idx
        return pawns, kings, opponent_pawns, opponent_kings

    if is_white_turn:
        new_wp, new_wk, new_bp, new_bk = mirror_new_state(wp, wk, bp, bk, WHITE_PROMOTION)
    else:
        new_bp, new_bk, new_wp, new_wk = mirror_new_state(bp, bk, wp, wk, BLACK_PROMOTION)
    return new_wp, new_bp, new_wk, new_bk


def move_priority(move, wk, bk, is_white_turn):
    fr, to, captures, promoted = move
    priority = 0
    opponent_kings = bk if is_white_turn else wk

    priority += 10 * len(captures)
    for square in captures:
        if opponent_kings >> square & 1:
            priority += 10
    if promoted:
        priority += 15
    if to in CENTER_BONUS:
        priority += 5
    return priority


def order_moves(moves, wk, bk, is_white_turn, tt_move=None):
    moves.sort(key=lambda move: move_priority(move, wk, bk, is_white_turn), reverse=True)
    # the best move from the previous (shallower) search goes first, it gives the most cutoffs
    if tt_move in moves:
        moves.remove(tt_move)
        moves.insert(0, tt_move)
    return moves


def minimax_alphabeta(wp, bp, wk, bk, is_white_turn, pos_hash, depth, max_depth, alpha, beta):
    global nodes_visited
    nodes_visited += 1

    # depth = distance from the root, used to prefer faster wins
    if (bp | bk) == 0:
        return WIN - depth
    if (wp | wk) == 0:
        return -WIN + depth

    depth_left = max_depth - depth
    entry = HASH_TABLE.get(pos_hash)
    tt_move = None
    if entry:
        old_depth_left, value, flag, tt_move = entry
        if old_depth_left >= depth_left:
            if flag == EXACT:
                return value
            if flag == LOWER and value >= beta:
                return value
            if flag == UPPER and value <= alpha:
                return value

    if depth_left <= 0:
        # don't stop in the middle of an exchange: captures are mandatory,
        # so the static evaluation would be wrong (horizon effect)
        moves = generate_captures(wp, bp, wk, bk, is_white_turn)
        if not moves:
            return evaluate_position(wp, bp, wk, bk)
    else:
        moves = generate_moves(wp, bp, wk, bk, is_white_turn)
        if not moves:
            # no moves = lost
            return -WIN + depth if is_white_turn else WIN - depth

    order_moves(moves, wk, bk, is_white_turn, tt_move)
    alpha_start, beta_start = alpha, beta
    best_score = -INF if is_white_turn else INF
    best_move = None

    for move in moves:
        child_hash = update_hash(move, wp, bp, is_white_turn, PIECES_HASH, pos_hash)
        child = new_state(move, is_white_turn, wp, bp, wk, bk)
        score = minimax_alphabeta(*child, not is_white_turn, child_hash, depth + 1, max_depth, alpha, beta)

        if is_white_turn:
            if score > best_score:
                best_score, best_move = score, move
            alpha = max(alpha, score)
        else:
            if score < best_score:
                best_score, best_move = score, move
            beta = min(beta, score)
        if beta <= alpha:
            break

    # after a cutoff we don't know the exact value, only a bound
    if best_score <= alpha_start:
        flag = UPPER
    elif best_score >= beta_start:
        flag = LOWER
    else:
        flag = EXACT
    store(HASH_TABLE, pos_hash, depth_left, best_score, flag, best_move)
    return best_score


def get_best_move(wp, bp, wk, bk, is_white_turn, chosen_depth=6, verbose=True):
    global nodes_visited
    nodes_visited = 0
    # mate scores depend on the distance from the root, so old entries can't be reused
    HASH_TABLE.clear()
    start = time.time()

    moves = generate_moves(wp, bp, wk, bk, is_white_turn)
    if not moves:
        return None
    if len(moves) == 1:
        return moves[0]

    pos_hash = hash_position(wp, bp, wk, bk, PIECES_HASH, is_white_turn)
    best_move = None
    best_score = 0

    # iterative deepening: search 1, 2, ... chosen_depth.
    # looks like extra work, but the previous iteration fills the table with good move ordering
    for max_depth in range(1, chosen_depth + 1):
        alpha, beta = -INF, INF
        best_score = -INF if is_white_turn else INF
        order_moves(moves, wk, bk, is_white_turn, best_move)

        for move in moves:
            child_hash = update_hash(move, wp, bp, is_white_turn, PIECES_HASH, pos_hash)
            child = new_state(move, is_white_turn, wp, bp, wk, bk)
            score = minimax_alphabeta(*child, not is_white_turn, child_hash, 1, max_depth, alpha, beta)

            if is_white_turn and score > best_score:
                best_score, best_move = score, move
                alpha = score
            elif not is_white_turn and score < best_score:
                best_score, best_move = score, move
                beta = score

        # forced win found, no need to search deeper
        if abs(best_score) > WIN - 1000:
            break

    if verbose:
        spent = time.time() - start
        nps = int(nodes_visited / spent) if spent > 0.01 else nodes_visited * 100
        print(f"Depth: {max_depth}, Score: {best_score}, Time: {spent:.2f}s, Nodes: {nodes_visited:,}, NPS: {nps:,}")
    return best_move

from alpha_beta import get_best_move, new_state
from move_generation import generate_moves
from notation import square, move_to_str, print_board

LEVELS = {
    1: ('EASY', 4),
    2: ('NORMAL', 8),
    3: ('HARD', 10),
    4: ('IMPOSSIBLE', 12),
}
START = (0b11111111111100000000000000000000, 0b00000000000000000000111111111111, 0, 0)
# russian rules: 15 moves (30 half-moves) only with kings and without captures is a draw
DRAW_LIMIT = 30


def input_my_board():
    # set up a position, e.g. "wp c3", "bk e5". empty line to finish
    position = {'wp': 0, 'bp': 0, 'wk': 0, 'bk': 0}
    while True:
        print_board(position['wp'], position['bp'], position['wk'], position['bk'])
        line = input("Piece and square (wp c3, bk e5...), empty line to finish: ").strip().lower()
        if not line:
            break
        try:
            piece, name = line.split()
            idx = square(name)
            if piece not in position:
                raise ValueError(piece)
        except (ValueError, IndexError):
            print("Incorrect input")
            continue
        for key in position:
            position[key] &= ~(1 << idx)
        position[piece] |= 1 << idx
    return position['wp'], position['bp'], position['wk'], position['bk']


def ask_player_move(moves):
    names = [move_to_str(m) for m in moves]
    for i, name in enumerate(names):
        print(f"{i + 1}: {name}")
    while True:
        answer = input("Your move (number or c3-d4): ").strip().lower()
        if answer.isdigit() and 1 <= int(answer) <= len(moves):
            return moves[int(answer) - 1]
        # c3:e5 and c3-e5 are both fine
        answer = answer.replace('x', ':').replace(':', '-')
        for move, name in zip(moves, names):
            if name.replace(':', '-') == answer:
                return move
        print("No such move")


def game(depth):
    if input("Play from chosen position? y/N: ").strip().lower() == 'y':
        wp, bp, wk, bk = input_my_board()
        is_white_turn = input("Who moves first? w/B: ").strip().lower() == 'w'
    else:
        wp, bp, wk, bk = START
        is_white_turn = False  # black is at the bottom of the board and moves first
    player_is_white = input("Play as white or black? W/b: ").strip().lower() != 'b'

    quiet_king_moves = 0
    while True:
        print_board(wp, bp, wk, bk)
        moves = generate_moves(wp, bp, wk, bk, is_white_turn)
        if not moves:
            print("BLACK WON!" if is_white_turn else "WHITE WON!")
            return
        if quiet_king_moves >= DRAW_LIMIT:
            print("DRAW (15 moves with kings and no captures)")
            return

        if is_white_turn == player_is_white:
            move = ask_player_move(moves)
        else:
            move = get_best_move(wp, bp, wk, bk, is_white_turn, chosen_depth=depth)
            print("Engine:", move_to_str(move))

        kings = wk if is_white_turn else bk
        if move[2] or not (kings >> move[0] & 1):
            quiet_king_moves = 0
        else:
            quiet_king_moves += 1

        wp, bp, wk, bk = new_state(move, is_white_turn, wp, bp, wk, bk)
        is_white_turn = not is_white_turn


def choose_depth():
    print("Choose level:")
    for key, (name, depth) in LEVELS.items():
        print(f"{key}: {name} (depth {depth})")
    print("5: CUSTOM")
    while True:
        try:
            choice = int(input())
            if choice in LEVELS:
                return LEVELS[choice][1]
            if choice == 5:
                depth = int(input("Input depth: "))
                if depth < 1 or depth > 20:
                    print("Depth should be from 1 to 20")
                    continue
                if depth > 12:
                    ans = input("Searching so deep can take minutes for one move. Are you sure? y/N: ")
                    if ans.strip().lower() != 'y':
                        continue
                return depth
        except ValueError:
            pass
        print("Input a number from 1 to 5")


if __name__ == '__main__':
    game(choose_depth())

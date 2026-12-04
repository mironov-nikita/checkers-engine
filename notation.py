FILES = 'abcdefgh'


def square_name(idx):
    row, k = divmod(idx, 4)
    return FILES[2 * k + row % 2] + str(row + 1)


def square(name):
    file, row = FILES.index(name[0]), int(name[1]) - 1
    if (file - row % 2) % 2:
        raise ValueError(f"{name} is a light square")
    return row * 4 + (file - row % 2) // 2


def move_to_str(move):
    fr, to, captures, promoted = move
    return square_name(fr) + (':' if captures else '-') + square_name(to)


def print_board(wp, bp, wk, bk):
    print()
    for row in range(7, -1, -1):
        line = f" {row + 1} "
        for file in range(8):
            if (file + row) % 2:
                line += '   '
                continue
            idx = row * 4 + (file - row % 2) // 2
            if wp >> idx & 1:
                piece = 'w'
            elif bp >> idx & 1:
                piece = 'b'
            elif wk >> idx & 1:
                piece = 'W'
            elif bk >> idx & 1:
                piece = 'B'
            else:
                piece = '.'
            line += f' {piece} '
        print(line)
    print('    ' + '  '.join(FILES))
    print()

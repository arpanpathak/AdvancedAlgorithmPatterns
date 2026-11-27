def is_robot_bounded(instructions: str) -> bool:
    """
    @param instructions: G/L/R commands
    @return:             true iff the path is bounded
    """
    x = y = 0
    dir = 0                                  # 0=N 1=E 2=S 3=W
    dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]

    for c in instructions:
        if c == "G":
            x += dirs[dir][0]
            y += dirs[dir][1]
        elif c == "L":
            dir = (dir + 3) % 4
        else:
            dir = (dir + 1) % 4

    return (x == 0 and y == 0) or dir != 0

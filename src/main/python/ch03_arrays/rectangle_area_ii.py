def rectangle_area(rectangles: list[list[int]]) -> int:
    """
    @param rectangles: [x1, y1, x2, y2] list
    @return:           union area mod 1e9+7
    """
    MOD = 10**9 + 7

    xs = sorted({x for rect in rectangles for x in (rect[0], rect[2])})
    total = 0

    for i in range(len(xs) - 1):
        x1, x2 = xs[i], xs[i + 1]
        if x1 == x2:
            continue

        ys = sorted(
            (rect[1], rect[3]) for rect in rectangles
            if rect[0] <= x1 and x2 <= rect[2]
        )
        if not ys:
            continue

        height = 0
        bottom = top = -1

        for y1, y2 in ys:
            if y1 > top:
                height += top - bottom
                bottom, top = y1, y2
            else:
                top = max(top, y2)
        height += top - bottom

        total = (total + (x2 - x1) * height) % MOD

    return total

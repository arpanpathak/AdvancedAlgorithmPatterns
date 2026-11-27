def count_rectangles(points: list[list[int]]) -> int:
    """
    @param points: list of (x, y)
    @return:       number of axis-aligned rectangles
    """
    point_set = {(x, y) for x, y in points}
    count = 0

    for i in range(len(points)):
        x1, y1 = points[i]

        for j in range(i + 1, len(points)):
            x2, y2 = points[j]

            if x1 == x2 or y1 == y2:
                continue                     # not a diagonal

            if (x1, y2) in point_set and (x2, y1) in point_set:
                count += 1                   # the other two corners exist

    return count // 2                        # each rectangle counted twice

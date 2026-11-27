def max_points(points: list[list[int]]) -> int:
    """
    @param points: point coordinates
    @return:       max points on a single line
    """
    if len(points) <= 2:
        return len(points)

    best = 1

    for i, (x1, y1) in enumerate(points):
        same = 1
        slopes = {}

        for x2, y2 in points[i + 1:]:
            dx, dy = x2 - x1, y2 - y1

            if dx == 0 and dy == 0:
                same += 1
                best = max(best, same)
                continue

            if dx == 0:
                slope = float("inf")
            elif dy == 0:
                slope = 0.0
            else:
                slope = dy / dx

            slopes[slope] = slopes.get(slope, 0) + 1
            best = max(best, slopes[slope] + same)

    return best

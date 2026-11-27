def outer_trees(trees: list[list[int]]) -> list[list[int]]:
    """
    @param trees: point coordinates
    @return:      the convex hull (fence posts)
    """
    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def half(points):
        hull = []

        for p in points:
            while len(hull) >= 2 and cross(hull[-2], hull[-1], p) < 0:
                hull.pop()              # clockwise turn: inside
            hull.append(p)

        return hull

    if len(trees) <= 3:
        return trees

    points = sorted(trees)              # by x, then y
    lower = half(points)
    upper = half(points[::-1])

    return list({tuple(p) for p in lower + upper})

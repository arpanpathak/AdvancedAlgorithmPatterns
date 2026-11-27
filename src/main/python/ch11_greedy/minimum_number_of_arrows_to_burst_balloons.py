def find_min_arrow_shots(points: list[list[int]]) -> int:
    """
    @param points: balloon spans [x_start, x_end]
    @return:       minimum arrows to burst all balloons
    """
    if not points:
        return 0

    points.sort(key=lambda p: p[1])          # sort by end

    arrows = 1                               # at least one arrow is required
    cluster_end = points[0][1]

    for start, end in points:
        if cluster_end < start:              # no overlap with the current cluster
            arrows += 1
            cluster_end = end

    return arrows

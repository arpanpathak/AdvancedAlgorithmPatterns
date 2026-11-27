def segments_intersect(
    a: tuple[int, int],
    b: tuple[int, int],
    c: tuple[int, int],
    d: tuple[int, int],
) -> bool:
    def orientation(p: tuple[int, int], q: tuple[int, int], r: tuple[int, int]) -> int:
        cross = (q[0] - p[0]) * (r[1] - q[1]) - (q[1] - p[1]) * (r[0] - q[0])
        if cross > 0:
            return -1
        if cross < 0:
            return 1

        return 0

    def on_segment(p: tuple[int, int], start: tuple[int, int], end: tuple[int, int]) -> bool:
        return (
            min(start[0], end[0]) <= p[0] <= max(start[0], end[0])
            and min(start[1], end[1]) <= p[1] <= max(start[1], end[1])
        )

    abc = orientation(a, b, c)
    abd = orientation(a, b, d)
    cda = orientation(c, d, a)
    cdb = orientation(c, d, b)

    if abc != abd and cda != cdb:
        return True

    return (
        (abc == 0 and on_segment(c, a, b))
        or (abd == 0 and on_segment(d, a, b))
        or (cda == 0 and on_segment(a, c, d))
        or (cdb == 0 and on_segment(b, c, d))
    )

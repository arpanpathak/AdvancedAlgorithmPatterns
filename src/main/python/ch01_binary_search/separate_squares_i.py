def separate_squares(squares: list[list[int]]) -> float:
    low = float("inf")
    high = float("-inf")
    total_area = 0.0

    for _, y, side in squares:
        low = min(low, float(y))
        high = max(high, float(y + side))
        total_area += float(side) * float(side)

    half_area = total_area / 2.0

    def area_below(y_line: float) -> float:
        area = 0.0

        for _, y, side in squares:
            if y + side <= y_line:
                area += side * side
            elif y < y_line:
                area += side * (y_line - y)

        return area

    for _ in range(60):
        if high - low <= 1e-6:
            break
        mid = low + (high - low) / 2.0
        if area_below(mid) < half_area:
            low = mid
        else:
            high = mid

    return high

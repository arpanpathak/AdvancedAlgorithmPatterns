def car_pooling(trips: list[list[int]], capacity: int) -> bool:
    """
    @param trips:    [passengers, from, to]
    @param capacity: seat count
    @return:         true iff all trips fit
    """
    diff = [0] * 1001

    for passengers, fr, to in trips:
        diff[fr] += passengers
        diff[to] -= passengers

    on_board = 0

    for p in diff:
        on_board += p
        if on_board > capacity:
            return False

    return True

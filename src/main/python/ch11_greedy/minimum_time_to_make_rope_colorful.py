def min_cost(colors: str, needed_time: list[int]) -> int:
    """
    @param colors:      balloon colors
    @param needed_time: removal times
    @return:            min total removal time
    """
    total = 0

    for i in range(1, len(needed_time)):
        if colors[i] == colors[i - 1]:
            total += min(needed_time[i], needed_time[i - 1])
            needed_time[i] = max(needed_time[i], needed_time[i - 1])

    return total

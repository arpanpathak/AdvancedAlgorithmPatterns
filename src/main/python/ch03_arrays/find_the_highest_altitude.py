def largest_altitude(gain: list[int]) -> int:
    """
    @param gain: altitude changes
    @return:     highest altitude reached
    """
    current = highest = 0

    for g in gain:
        current += g
        highest = max(highest, current)

    return highest

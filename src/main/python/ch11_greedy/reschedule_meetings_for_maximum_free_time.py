def max_free_time(event_time: int, k: int, start_time: list[int], end_time: list[int]) -> int:
    """
    @param event_time: day length
    @param k:          movable meetings
    @param start_time: meeting starts
    @param end_time:   meeting ends
    @return:           max contiguous free time
    """
    gaps = [start_time[0]]

    for i in range(1, len(start_time)):
        gaps.append(start_time[i] - end_time[i - 1])
    gaps.append(event_time - end_time[-1])

    window = sum(gaps[:k + 1])
    best = window

    for i in range(k + 1, len(gaps)):
        window += gaps[i] - gaps[i - k - 1]
        best = max(best, window)

    return best

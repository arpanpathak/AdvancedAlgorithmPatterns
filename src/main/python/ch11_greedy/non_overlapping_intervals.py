def erase_overlap_intervals(intervals: list[list[int]]) -> int:
    """
    @param intervals: [start, end] pairs
    @return:          minimum intervals to remove for a non-overlapping set
    """
    intervals.sort()                            # sort by start

    removed = 0
    prev_end = intervals[0][1]

    for i in range(1, len(intervals)):
        if intervals[i][0] < prev_end:          # overlap
            removed += 1
            prev_end = min(prev_end, intervals[i][1])   # keep the earlier-ending one
        else:
            prev_end = intervals[i][1]

    return removed

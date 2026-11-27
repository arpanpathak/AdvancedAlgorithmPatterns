def merge(intervals: list[list[int]]) -> list[list[int]]:
    """
    @param intervals: the intervals to merge, each [start, end] inclusive
    @return:          the merged non-overlapping intervals
    """
    intervals.sort(key=lambda iv: iv[0])        # sort by start
    result: list[list[int]] = []

    for start, end in intervals:
        if not result or start > result[-1][1]:
            result.append([start, end])         # no overlap: flush + start new
        else:
            result[-1][1] = max(result[-1][1], end)   # overlap: extend

    return result

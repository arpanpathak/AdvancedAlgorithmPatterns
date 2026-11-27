def can_attend_meetings(intervals: list[list[int]]) -> bool:
    """
    @param intervals: intervals[i] = [start, end], half-open
    @return:          true iff no two intervals overlap
    """
    intervals.sort()                             # sort by start

    for i in range(len(intervals) - 1):
        if intervals[i + 1][0] < intervals[i][1]:   # next starts before this ends
            return False

    return True

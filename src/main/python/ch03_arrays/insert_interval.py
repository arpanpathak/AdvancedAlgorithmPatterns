def insert(intervals: list[list[int]], new_interval: list[int]) -> list[list[int]]:
    """
    @param intervals:    the sorted, non-overlapping intervals
    @param new_interval: the interval to insert
    @return:             the updated sorted, non-overlapping intervals
    """
    result: list[list[int]] = []
    i, n = 0, len(intervals)

    while i < n and intervals[i][1] < new_interval[0]:        # phase 1: before
        result.append(intervals[i])
        i += 1

    merged = list(new_interval)

    while i < n and intervals[i][0] <= merged[1]:             # phase 2: overlap
        merged[0] = min(merged[0], intervals[i][0])
        merged[1] = max(merged[1], intervals[i][1])
        i += 1
    result.append(merged)

    result.extend(intervals[i:])                              # phase 3: after
    return result

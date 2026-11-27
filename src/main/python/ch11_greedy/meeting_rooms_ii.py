import heapq

def min_meeting_rooms(intervals: list[list[int]]) -> int:
    """
    @param intervals: intervals[i] = [start, end], half-open
    @return:          minimum number of rooms needed
    """
    intervals.sort()                                 # by start
    heap = []                                        # end times of ongoing meetings

    for start, end in intervals:
        if heap and start >= heap[0]:                # earliest-ending room is free: reuse
            heapq.heappop(heap)
        heapq.heappush(heap, end)                    # this meeting occupies a room

    return len(heap)                                 # peak occupancy = rooms needed

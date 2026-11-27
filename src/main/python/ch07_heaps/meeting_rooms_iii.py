import heapq

def most_booked(n: int, meetings: list[list[int]]) -> int:
    """
    @param n:        number of rooms (0..n-1)
    @param meetings: meetings[i] = [start, end]
    @return:         the room that hosted the most meetings (smallest index on ties)
    """
    meetings.sort()                                    # by start time
    usage = [0] * n
    busy = []                                          # (endTime, index)
    free = list(range(n))
    heapq.heapify(free)

    for start, end in meetings:
        duration = end - start

        while busy and busy[0][0] <= start:            # release freed rooms
            heapq.heappush(free, heapq.heappop(busy)[1])

        if free:
            room = heapq.heappop(free)                 # lowest-numbered free room
            heapq.heappush(busy, (start + duration, room))
            usage[room] += 1
        else:
            earliest_end, room = heapq.heappop(busy)   # delay into earliest-freed room
            heapq.heappush(busy, (earliest_end + duration, room))
            usage[room] += 1

    return usage.index(max(usage))

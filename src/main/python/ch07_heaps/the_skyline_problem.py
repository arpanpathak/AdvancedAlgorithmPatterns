from collections import defaultdict
import heapq

def get_skyline(buildings: list[list[int]]) -> list[list[int]]:
    """
    @param buildings: [left, right, height]
    @return:          skyline key points [[x, height], ...]
    """
    points = []

    for l, r, h in buildings:
        points.append((l, -h))     # start = negative
        points.append((r, h))      # end = positive
    points.sort()

    max_heap = [0]                 # active heights (max at top); 0 = ground
    counts = defaultdict(int)      # height -> occurrences (lazy deletion)
    counts[0] = 1
    result = []
    prev = 0

    for x, h in points:
        if h < 0:                  # start
            heapq.heappush(max_heap, h)          # h is negative; Python's heap is min -> store -h
            counts[-h] += 1
        else:                      # end: lazy-delete one occurrence
            counts[h] -= 1

            while max_heap and counts[-max_heap[0]] == 0:
                heapq.heappop(max_heap)

        current = -max_heap[0]
        if current != prev:        # the outline changed
            result.append([x, current])
            prev = current

    return result

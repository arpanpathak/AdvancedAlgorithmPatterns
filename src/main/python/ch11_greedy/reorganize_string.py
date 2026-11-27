import heapq

def reorganize_string(s: str) -> str:
    """
    @param s: input string
    @return:  rearrangement with no equal adjacent characters, or ""
    """
    count = {}

    for c in s:
        count[c] = count.get(c, 0) + 1

    if max(count.values()) > (len(s) + 1) // 2:
        return ""                             # pigeonhole: impossible

    heap = [(-cnt, c) for c, cnt in count.items()]   # max-heap by count (negated)
    heapq.heapify(heap)
    wait = []                                 # cooldown window

    result = []

    while heap:
        neg_cnt, c = heapq.heappop(heap)      # most frequent remaining
        result.append(c)

        wait.append((neg_cnt + 1, c))         # one copy consumed
        if len(wait) > 1:                     # cooldown of 1 expired
            released = wait.pop(0)
            if released[0] < 0:
                heapq.heappush(heap, released)

    return "".join(result) if len(result) == len(s) else ""

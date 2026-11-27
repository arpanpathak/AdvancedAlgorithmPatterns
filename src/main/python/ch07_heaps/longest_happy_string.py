import heapq

def longest_diverse_string(a: int, b: int, c: int) -> str:
    """
    @param a: count of 'a'
    @param b: count of 'b'
    @param c: count of 'c'
    @return:  the longest happy string
    """
    heap = []

    for ch, cnt in (("a", a), ("b", b), ("c", c)):
        if cnt:
            heapq.heappush(heap, (-cnt, ch))

    result = []
    last, run = "", 0

    while heap:
        cnt, ch = heapq.heappop(heap)
        if last == ch and run == 2:
            if not heap:
                break
            alt_cnt, alt = heapq.heappop(heap)   # second-most frequent
            result.append(alt)
            last, run = alt, 1
            if alt_cnt + 1 < 0:
                heapq.heappush(heap, (alt_cnt + 1, alt))
            heapq.heappush(heap, (cnt, ch))      # the blocked char returns
        else:
            result.append(ch)
            if cnt + 1 < 0:
                heapq.heappush(heap, (cnt + 1, ch))
            if last == ch:
                run += 1
            else:
                last, run = ch, 1

    return "".join(result)

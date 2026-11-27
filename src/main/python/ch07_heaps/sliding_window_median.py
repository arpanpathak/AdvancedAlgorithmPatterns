import heapq

def median_sliding_window(nums: list[int], k: int) -> list[float]:
    """
    @param nums: the input array
    @param k:    sliding window size
    @return:     the median of every window of size k
    """
    lower = []          # max-heap (negated values)
    upper = []          # min-heap
    dead = {}           # value -> dead multiplicity

    def prune() -> None:
        while lower and -lower[0] in dead and dead[-lower[0]] > 0:
            x = -heapq.heappop(lower)
            dead[x] -= 1
            if dead[x] == 0:
                del dead[x]
        while upper and upper[0] in dead and dead[upper[0]] > 0:
            x = heapq.heappop(upper)
            dead[x] -= 1
            if dead[x] == 0:
                del dead[x]

    def balance() -> None:
        if len(lower) > len(upper) + 1:
            heapq.heappush(upper, -heapq.heappop(lower))
        if len(upper) > len(lower):
            heapq.heappush(lower, -heapq.heappop(upper))

    result = []

    for i, num in enumerate(nums):
        if not lower or num <= -lower[0]:
            heapq.heappush(lower, -num)
        else:
            heapq.heappush(upper, num)
        balance()

        if i >= k:                                   # mark the leaving element dead
            old = nums[i - k]
            dead[old] = dead.get(old, 0) + 1

        prune()
        balance()                                    # pruning shifts sizes!

        if i >= k - 1:
            result.append(-lower[0] if len(lower) > len(upper)
                          else (-lower[0] + upper[0]) / 2.0)

    return result

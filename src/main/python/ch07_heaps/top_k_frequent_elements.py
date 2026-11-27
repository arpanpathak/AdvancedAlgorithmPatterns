import heapq

def top_k_frequent(nums: list[int], k: int) -> list[int]:
    """
    @param nums: input array
    @param k:    how many top-frequency elements to return
    @return:     the k most frequent elements
    """
    freq = {}

    for num in nums:                       # Phase 1: count
        freq[num] = freq.get(num, 0) + 1

    # Phase 2: min-heap of size k, ordered by frequency
    min_heap = []

    for num, count in freq.items():
        heapq.heappush(min_heap, (count, num))
        if len(min_heap) > k:
            heapq.heappop(min_heap)        # evict the least frequent

    return [num for _, num in min_heap]

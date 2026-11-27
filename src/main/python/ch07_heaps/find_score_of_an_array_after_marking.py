import heapq

def find_score(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     the final score
    """
    n = len(nums)
    marked = [False] * n
    heap = [(v, i) for i, v in enumerate(nums)]
    heapq.heapify(heap)

    score = 0

    while heap:
        value, idx = heapq.heappop(heap)
        if marked[idx]:
            continue

        score += value
        marked[idx] = True
        if idx > 0:
            marked[idx - 1] = True
        if idx < n - 1:
            marked[idx + 1] = True

    return score

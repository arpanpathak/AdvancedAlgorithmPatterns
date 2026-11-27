import random

def top_k_frequent(nums: list[int], k: int) -> list[int]:
    """
    @param nums: input array
    @param k:    how many top-frequency elements to return
    @return:     the k most frequent elements (any order)
    """
    from collections import Counter

    freq = Counter(nums)                             # count frequencies
    unique = list(freq.keys())

    def partition(start: int, end: int) -> int:
        pivot_idx = random.randint(start, end)       # random pivot
        unique[pivot_idx], unique[end] = unique[end], unique[pivot_idx]
        pivot = freq[unique[end]]

        i = start

        for j in range(start, end):
            if freq[unique[j]] >= pivot:             # high frequency first
                unique[i], unique[j] = unique[j], unique[i]
                i += 1
        unique[i], unique[end] = unique[end], unique[i]
        return i

    start, end = 0, len(unique) - 1

    while start < end:
        pivot_index = partition(start, end)
        if pivot_index < k - 1:
            start = pivot_index + 1
        elif pivot_index > k - 1:
            end = pivot_index - 1
        else:
            break

    return unique[:k]

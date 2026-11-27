def unique_occurrences(arr: list[int]) -> bool:
    """
    @param arr: input array
    @return:    true iff every frequency occurs exactly once
    """
    from collections import Counter
    counts = Counter(arr)
    return len(set(counts.values())) == len(counts)

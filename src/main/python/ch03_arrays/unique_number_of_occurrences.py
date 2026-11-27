def unique_occurrences(arr: list[int]) -> bool:
    """
    @param arr: input array
    @return:    true iff all frequencies are distinct
    """
    from collections import Counter
    freq = Counter(arr)
    return len(set(freq.values())) == len(freq)

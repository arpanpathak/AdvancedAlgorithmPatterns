def least_interval(tasks: list[str], n: int) -> int:
    """
    @param tasks: task types (each takes one unit)
    @param n:     minimum separation between identical tasks
    @return:      minimum total time (tasks + idle)
    """
    from collections import Counter

    freq = Counter(tasks).values()
    max_freq = max(freq)
    max_count = sum(1 for f in freq if f == max_freq)

    return max(len(tasks), (max_freq - 1) * (n + 1) + max_count)

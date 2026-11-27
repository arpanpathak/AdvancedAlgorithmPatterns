def min_swaps(s: str) -> int:
    """
    @param s: bracket string
    @return:  min swaps
    """
    imbalance = max_imbalance = 0

    for ch in s:
        imbalance += 1 if ch == "]" else -1
        max_imbalance = max(max_imbalance, imbalance)

    return (max_imbalance + 1) // 2

def guess_number(n: int, guess: callable) -> int:
    """
    @param n:     the upper bound of the secret range [1, n]
    @param guess: the oracle; guess(num) -> -1 (too big), 1 (too small), 0 (hit)
    @return:      the secret number
    """
    start, end = 1, n

    while start <= end:
        mid = start + (end - start) // 2
        distance = guess(mid)
        if distance == 0:
            return mid
        if distance < 0:
            end = mid - 1        # guessed too big
        else:
            start = mid + 1      # guessed too small

    return -1

def hamming_weight(n: int) -> int:
    """
    @param n: unsigned 32-bit integer
    @return:  the number of set bits in n
    """
    count = 0

    while n:
        n &= n - 1                  # clear the lowest set bit
        count += 1

    return count

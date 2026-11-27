def reverse_bits(n: int) -> int:
    """
    @param n: unsigned 32-bit integer
    @return:  its bits reversed
    """
    result = 0

    for _ in range(32):
        result = (result << 1) | (n & 1)   # shift left and add the lowest bit
        n >>= 1                            # unsigned shift (Python ints are infinite)

    return result

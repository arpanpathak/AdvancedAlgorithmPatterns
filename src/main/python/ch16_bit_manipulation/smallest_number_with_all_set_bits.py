def smallest_number(n: int) -> int:
    """
    @param n: positive integer
    @return:  smallest number >= n whose bits are all set
    """
    if n <= 1:
        return 1

    msb = 0

    while (1 << msb) <= n:
        msb += 1                        # position above n's top bit

    return (1 << msb) - 1               # all bits set up to that position

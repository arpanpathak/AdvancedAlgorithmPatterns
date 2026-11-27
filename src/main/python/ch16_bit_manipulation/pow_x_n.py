def my_pow(x: float, n: int) -> float:
    """
    @param x: base
    @param n: exponent (may be negative)
    @return:  x raised to n
    """
    if n < 0:
        x = 1 / x
        n = -n

    result = 1.0

    while n > 0:
        if n % 2 == 1:
            result *= x          # this bit is set
        x *= x                   # square for the next bit
        n //= 2

    return result

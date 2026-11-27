def divide(dividend: int, divisor: int) -> int:
    """
    @param dividend: numerator
    @param divisor:  denominator (nonzero)
    @return:         truncated quotient
    """
    if dividend == -(2**31) and divisor == -1:
        return 2**31 - 1

    sign = -1 if (dividend < 0) ^ (divisor < 0) else 1

    dvd, dvs = abs(dividend), abs(divisor)
    quotient = 0

    while dvd >= dvs:
        temp, multiple = dvs, 1

        while (temp << 1) <= dvd:
            temp <<= 1
            multiple <<= 1
        dvd -= temp
        quotient += multiple

    return sign * quotient

def reverse(x: int) -> int:
    """
    @param x: input integer
    @return:  reversed digits, or 0 on overflow
    """
    sign = -1 if x < 0 else 1
    num = abs(x)
    reversed_num = 0

    while num:
        reversed_num = reversed_num * 10 + num % 10
        num //= 10

    result = sign * reversed_num
    return result if -(2**31) <= result < 2**31 else 0

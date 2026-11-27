def max_value(n: str, x: int) -> str:
    """
    @param n: number string
    @param x: digit to insert
    @return:  maximized string
    """
    negative = n[0] == "-"
    xc = str(x)
    start = 1 if negative else 0

    for i in range(start, len(n)):
        if (n[i] > xc) if negative else (n[i] < xc):
            return n[:i] + xc + n[i:]

    return n + xc

def my_atoi(s: str) -> int:
    """
    @param s: input string
    @return:  parsed integer (clamped)
    """
    INT_MAX, INT_MIN = 2**31 - 1, -(2**31)

    i, n = 0, len(s)

    while i < n and s[i] == " ":
        i += 1

    sign = 1
    if i < n and s[i] in "+-":
        sign = -1 if s[i] == "-" else 1
        i += 1

    number = 0

    while i < n and s[i].isdigit():
        digit = int(s[i])

        if number > INT_MAX // 10 or (number == INT_MAX // 10 and digit > INT_MAX % 10):
            return INT_MAX if sign == 1 else INT_MIN
        number = number * 10 + digit
        i += 1

    return sign * number

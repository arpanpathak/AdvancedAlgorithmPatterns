def calculate(s: str) -> int:
    """
    @param s: expression with + - ( ) and spaces
    @return:  the evaluated value
    """
    result = 0
    number = 0
    sign = 1
    signs = [1]

    for c in s:
        if c.isdigit():
            number = number * 10 + int(c)
        elif c == "+":
            result += sign * number
            number = 0
            sign = signs[-1]
        elif c == "-":
            result += sign * number
            number = 0
            sign = -signs[-1]
        elif c == "(":
            signs.append(sign)
        elif c == ")":
            signs.pop()

    return result + sign * number

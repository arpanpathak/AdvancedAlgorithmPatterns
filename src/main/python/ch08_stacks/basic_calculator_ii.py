def calculate(s: str) -> int:
    """
    @param s: expression with + - * / (no parentheses)
    @return:  the evaluated value
    """
    current = result = last = 0
    op = "+"

    for i, c in enumerate(s):
        if c.isdigit():
            current = current * 10 + int(c)

        if (not c.isdigit() and c != " ") or i == len(s) - 1:
            if op == "+":
                result += last
                last = current
            elif op == "-":
                result += last
                last = -current
            elif op == "*":
                last *= current
            else:
                last = int(last / current)      # int() truncates toward zero
            op = c
            current = 0

    return result + last

def generate_parenthesis(n: int) -> list[str]:
    """
    @param n: number of parentheses pairs
    @return:  all well-formed strings of n pairs
    """
    result = []
    current = []

    def backtrack(open: int, close: int) -> None:
        if open == 0 and close == 0:             # all placed: complete
            result.append("".join(current))
            return

        if open > 0:                             # a '(' is always legal
            current.append("(")
            backtrack(open - 1, close)
            current.pop()                        # undo

        if close > open:                         # ')' only while a '(' is open
            current.append(")")
            backtrack(open, close - 1)
            current.pop()                        # undo

    backtrack(n, n)
    return result

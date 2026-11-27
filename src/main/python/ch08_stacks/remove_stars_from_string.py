def remove_stars(s: str) -> str:
    """
    @param s: input string
    @return:  star-processed string
    """
    stack = []

    for ch in s:
        if ch == "*":
            if stack:
                stack.pop()
        else:
            stack.append(ch)

    return "".join(stack)

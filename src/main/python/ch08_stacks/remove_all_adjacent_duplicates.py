def remove_duplicates(s: str) -> str:
    """
    @param s: input string
    @return:  string after removing adjacent equal pairs
    """
    stack = []

    for ch in s:
        if stack and stack[-1] == ch:
            stack.pop()
        else:
            stack.append(ch)

    return "".join(stack)

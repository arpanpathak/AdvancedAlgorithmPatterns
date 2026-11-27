def is_valid(s: str) -> bool:
    """
    @param s: input string of bracket characters
    @return:  true iff every opener is matched in correct nesting order
    """
    stack = []
    pairs = {")": "(", "]": "[", "}": "{"}

    for ch in s:
        if ch in pairs:                      # closer
            if not stack or stack.pop() != pairs[ch]:
                return False
        else:
            stack.append(ch)                 # opener: remember it

    return not stack

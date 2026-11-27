def remove_kdigits(num: str, k: int) -> str:
    """
    @param num: digit string (no leading zeros)
    @param k:   how many digits to remove
    @return:    smallest number obtainable after removing k digits
    """
    if k >= len(num):
        return "0"

    stack = []                               # kept digits; increasing invariant
    remaining = k

    for c in num:
        while remaining > 0 and stack and stack[-1] > c:
            remaining -= 1                   # pop larger kept digits
            stack.pop()
        stack.append(c)

    if remaining > 0:                        # trim increasing tail
        stack = stack[:-remaining]

    return "".join(stack).lstrip("0") or "0"

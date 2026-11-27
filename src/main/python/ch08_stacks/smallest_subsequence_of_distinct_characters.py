def smallest_subsequence(s: str) -> str:
    last_index = {ch: i for i, ch in enumerate(s)}
    in_stack: set[str] = set()
    stack: list[str] = []

    for i, c in enumerate(s):
        if c in in_stack:
            continue

        while stack and stack[-1] > c and last_index[stack[-1]] > i:
            in_stack.remove(stack.pop())

        stack.append(c)
        in_stack.add(c)

    return "".join(stack)

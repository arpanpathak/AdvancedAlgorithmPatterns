def remove_duplicate_letters(s: str) -> str:
    """
    @param s: input string
    @return:  smallest lexicographic result with each letter once
    """
    last = {ch: i for i, ch in enumerate(s)}
    placed = set()
    stack = []

    for i, ch in enumerate(s):
        if ch in placed:
            continue

        while stack and stack[-1] > ch and last[stack[-1]] > i:
            placed.remove(stack.pop())

        stack.append(ch)
        placed.add(ch)

    return "".join(stack)

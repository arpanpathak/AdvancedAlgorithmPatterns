def max_length(arr: list[str]) -> int:
    """
    @param arr: strings
    @return:    longest unique-char concatenation
    """
    best = 0

    def backtrack(index: int, mask: int, length: int) -> None:
        nonlocal best
        if index == len(arr):
            best = max(best, length)
            return

        backtrack(index + 1, mask, length)

        m = 0
        ok = True

        for ch in arr[index]:
            bit = 1 << (ord(ch) - ord("a"))
            if m & bit:
                ok = False
                break
            m |= bit

        if ok and (mask & m) == 0:
            backtrack(index + 1, mask | m, length + len(arr[index]))

    backtrack(0, 0, 0)
    return best

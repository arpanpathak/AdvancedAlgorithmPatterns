def largest_time_from_digits(arr: list[int]) -> str:
    """
    @param arr: four digits
    @return:    largest valid HH:MM or ""
    """
    best = ""
    used = [False] * 4

    def backtrack(cur: str) -> None:
        nonlocal best
        if len(cur) == 4:
            h, m = int(cur[:2]), int(cur[2:])
            if h <= 23 and m <= 59 and cur > best:
                best = cur

            return

        for i in range(4):
            if not used[i]:
                used[i] = True
                backtrack(cur + str(arr[i]))
                used[i] = False

    backtrack("")
    return best

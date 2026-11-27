def daily_temperatures(temperatures: list[int]) -> list[int]:
    """
    @param temperatures: daily temperatures
    @return:             days until a warmer day, 0 if none
    """
    result = [0] * len(temperatures)
    stack = []                                  # indices of unresolved days

    for i, temp in enumerate(temperatures):
        while stack and temp > temperatures[stack[-1]]:
            idx = stack.pop()
            result[idx] = i - idx               # first warmer day is i
        stack.append(i)

    return result

def equal_digit_frequency(s: str) -> int:
    """
    @param s: digit string
    @return:  count of distinct balanced substrings
    """
    n = len(s)
    prefix = [[0] * 10 for _ in range(n + 1)]

    for i in range(1, n + 1):
        prefix[i] = prefix[i - 1][:]
        prefix[i][int(s[i - 1])] += 1

    result = set()

    for start in range(n):
        for end in range(start, n):
            counts = [prefix[end + 1][d] - prefix[start][d] for d in range(10)]
            nonzero = [c for c in counts if c > 0]

            if nonzero and len(set(nonzero)) == 1:
                result.add(s[start:end + 1])

    return len(result)

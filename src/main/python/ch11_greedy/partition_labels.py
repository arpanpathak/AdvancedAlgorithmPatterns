def partition_labels(s: str) -> list[int]:
    """
    @param s: input string
    @return:  partition lengths
    """
    last = {ch: i for i, ch in enumerate(s)}

    result = []
    start = max_last = 0

    for i, ch in enumerate(s):
        max_last = max(max_last, last[ch])

        if i == max_last:
            result.append(i - start + 1)
            start = i + 1

    return result

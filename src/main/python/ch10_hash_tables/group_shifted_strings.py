def group_strings(strings: list[str]) -> list[list[str]]:
    """
    @param strings: input strings
    @return:        groups of shift-equivalent strings
    """
    groups = {}

    for s in strings:
        gaps = tuple((ord(s[i]) - ord(s[i - 1])) % 26 for i in range(1, len(s)))
        groups.setdefault(gaps, []).append(s)

    return list(groups.values())

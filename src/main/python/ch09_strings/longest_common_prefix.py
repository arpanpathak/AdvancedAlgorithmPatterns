def longest_common_prefix(strs: list[str]) -> str:
    """
    @param strs: array of strings
    @return:     longest prefix shared by all of them, "" if none
    """
    if not strs:
        return ""

    for i, c in enumerate(strs[0]):          # vertical: column by column
        for word in strs[1:]:
            if i >= len(word) or word[i] != c:
                return strs[0][:i]           # first disagreement ends the prefix

    return strs[0]

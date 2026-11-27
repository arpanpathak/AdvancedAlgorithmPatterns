def h_index(citations: list[int]) -> int:
    """
    @param citations: citations[i] = citation count of paper i
    @return:          the h-index
    """
    citations.sort(reverse=True)             # descending

    for i, c in enumerate(citations):
        if c < i + 1:
            return i                         # papers 0..i-1 met the bar

    return len(citations)                    # every paper met the bar

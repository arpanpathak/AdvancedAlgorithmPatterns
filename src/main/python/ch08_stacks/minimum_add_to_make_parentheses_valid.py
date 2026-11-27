def min_add_to_make_valid(s: str) -> int:
    """
    @param s: parentheses string
    @return:  min insertions to make it valid
    """
    open_ = stray = 0

    for ch in s:
        if ch == "(":
            open_ += 1
        elif open_ > 0:
            open_ -= 1
        else:
            stray += 1

    return open_ + stray

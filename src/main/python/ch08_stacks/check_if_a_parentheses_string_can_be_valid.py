def can_be_valid(s: str, locked: str) -> bool:
    """
    @param s:      parentheses string
    @param locked: '1' fixed, '0' flexible
    @return:       true iff the string can be valid
    """
    if len(s) % 2 != 0:
        return False

    open_count = 0

    for i, ch in enumerate(s):
        if ch == "(" or (ch == ")" and locked[i] == "0"):
            open_count += 1
        else:
            open_count -= 1

        if open_count < 0:
            return False

    close_count = 0

    for i in range(len(s) - 1, -1, -1):
        if s[i] == ")" or (s[i] == "(" and locked[i] == "0"):
            close_count += 1
        else:
            close_count -= 1

        if close_count < 0:
            return False

    return True

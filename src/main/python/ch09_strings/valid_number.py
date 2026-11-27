def is_number(s: str) -> bool:
    """
    @param s: input string
    @return:  true iff a valid number
    """
    has_num = has_dot = has_e = digits_after_e = False
    s = s.strip()

    for i, c in enumerate(s):
        if c.isdigit():
            has_num = True
            digits_after_e = True
        elif c == ".":
            if has_dot or has_e:
                return False
            has_dot = True
        elif c in "eE":
            if has_e or not has_num:
                return False
            has_e = True
            digits_after_e = False
        elif c in "+-":
            if i > 0 and s[i - 1] not in "eE":
                return False
        else:
            return False

    return has_num and digits_after_e

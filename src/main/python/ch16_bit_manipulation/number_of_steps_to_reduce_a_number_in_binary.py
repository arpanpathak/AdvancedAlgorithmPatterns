def num_steps(s: str) -> int:
    """
    @param s: binary number string
    @return:  steps to reduce to 1
    """
    steps = carry = 0

    for ch in reversed(s[1:]):
        digit = int(ch) + carry

        if digit % 2 == 1:
            steps += 2          # add 1 (even) + divide by 2
            carry = 1
        else:
            steps += 1          # divide by 2

    return steps + carry

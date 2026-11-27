def is_palindrome(s: str) -> bool:
    """
    @param s: input string
    @return:  true iff the alphanumerics mirror ignoring case
    """
    left, right = 0, len(s) - 1

    while left < right:
        if not s[left].isalnum():
            left += 1                     # skip invalid
        elif not s[right].isalnum():
            right -= 1                    # skip invalid
        elif s[left].lower() != s[right].lower():
            return False                  # mismatch
        else:
            left += 1
            right -= 1

    return True

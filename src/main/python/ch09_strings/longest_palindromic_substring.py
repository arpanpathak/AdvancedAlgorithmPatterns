def longest_palindrome(s: str) -> str:
    """
    @param s: input string
    @return:  a longest palindromic substring
    """
    def expand(left: int, right: int) -> tuple[int, int]:
        while left >= 0 and right < len(s) and s[left] == s[right]:
            left -= 1
            right += 1

        return left + 1, right - left - 1      # (start, length) of the palindrome

    start = best = 0

    for i in range(len(s)):
        for l, length in (expand(i, i), expand(i, i + 1)):   # odd and even centers
            if length > best:
                best = length
                start = l

    return s[start:start + best]

def partition(s: str) -> list[list[str]]:
    """
    @param s: input string
    @return:  all partitions of s into palindromic substrings
    """
    result = []
    path = []

    def is_palindrome(l: int, r: int) -> bool:
        while l < r:
            if s[l] != s[r]:
                return False
            l += 1
            r -= 1

        return True

    def dfs(start: int) -> None:
        if start == len(s):                # every character consumed: complete
            result.append(path[:])
            return
        for end in range(start, len(s)):
            if is_palindrome(start, end):  # only extend with palindromic pieces
                path.append(s[start:end + 1])
                dfs(end + 1)               # next piece starts after this one
                path.pop()                 # undo

    dfs(0)
    return result

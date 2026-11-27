def break_palindrome(palindrome: str) -> str:
    """
    @param palindrome: input palindrome
    @return:           lexicographically smallest non-palindrome, or ""
    """
    if len(palindrome) == 1:
        return ""

    arr = list(palindrome)

    for i in range(len(arr) // 2):
        if arr[i] != "a":
            arr[i] = "a"
            return "".join(arr)

    arr[-1] = "b"
    return "".join(arr)

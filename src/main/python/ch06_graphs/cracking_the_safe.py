def crack_safe(n: int, k: int) -> str:
    """
    @param n: password length
    @param k: digit count
    @return:  shortest string with every password
    """
    visited = set()
    result = []

    def dfs(prefix: str) -> None:
        for digit in map(str, range(k)):
            nxt = prefix + digit

            if nxt not in visited:
                visited.add(nxt)
                dfs(nxt[1:])
                result.append(digit)

    start = "0" * (n - 1)
    dfs(start)
    return "".join(result) + start

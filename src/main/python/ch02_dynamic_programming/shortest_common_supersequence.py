def shortest_common_supersequence(X: str, Y: str) -> str:
    """
    @param X: first string
    @param Y: second string
    @return:  shortest common supersequence
    """
    m, n = len(X), len(Y)
    dp = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            dp[i][j] = dp[i - 1][j - 1] + 1 if X[i - 1] == Y[j - 1] else max(dp[i - 1][j], dp[i][j - 1])

    scs = []
    i, j = m, n

    while i > 0 and j > 0:
        if X[i - 1] == Y[j - 1]:
            scs.append(X[i - 1]); i -= 1; j -= 1
        elif dp[i - 1][j] > dp[i][j - 1]:
            scs.append(X[i - 1]); i -= 1
        else:
            scs.append(Y[j - 1]); j -= 1

    scs.extend(X[:i])
    scs.extend(Y[:j])
    return "".join(reversed(scs))

def unbounded_knapsack(weights: list[int], values: list[int], capacity: int) -> int:
    """
    @param weights:  the weight of each item
    @param values:   the value of each item
    @param capacity: the total weight the knapsack can carry
    @return:         the maximum total value achievable with total weight <= capacity
    """
    dp = [0] * (capacity + 1)

    for w, v in zip(weights, values):
        for c in range(w, capacity + 1):       # ascending = unbounded semantics
            dp[c] = max(dp[c], dp[c - w] + v)

    return dp[capacity]

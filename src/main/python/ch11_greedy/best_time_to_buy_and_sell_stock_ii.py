def max_profit(prices: list[int]) -> int:
    """
    @param prices: daily prices
    @return:       maximum profit with unlimited transactions
    """
    return sum(max(0, prices[i] - prices[i - 1]) for i in range(1, len(prices)))

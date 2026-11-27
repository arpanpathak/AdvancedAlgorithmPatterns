def max_profit(prices: list[int], fee: int) -> int:
    """
    @param prices: daily prices
    @param fee:    per-transaction fee
    @return:       max profit
    """
    hold, cash = -prices[0], 0

    for price in prices[1:]:
        cash = max(cash, hold + price - fee)   # sell
        hold = max(hold, cash - price)         # buy

    return cash

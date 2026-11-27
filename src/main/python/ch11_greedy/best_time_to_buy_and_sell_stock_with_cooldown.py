from functools import lru_cache

def max_profit(prices: list[int]) -> int:
    """
    @param prices: daily prices
    @return:       max profit with one-day cooldown
    """
    @lru_cache(None)
    def solve(buy_at: int) -> int:
        if buy_at >= len(prices):
            return 0

        return max(
            [0] + [prices[sell] - prices[buy_at] + solve(sell + 2)
                   for sell in range(buy_at + 1, len(prices))]
        )

    return solve(0)

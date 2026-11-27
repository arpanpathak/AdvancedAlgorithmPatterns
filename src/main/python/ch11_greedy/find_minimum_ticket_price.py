def find_minimum_ticket_cost(departure: list[int], return_prices: list[int]) -> int:
    """
    @param departure:     departure costs by day
    @param return_prices: return costs by day
    @return:              minimum total trip cost
    """
    min_return = float("inf")
    min_cost = float("inf")

    for i in range(len(return_prices) - 1, -1, -1):
        min_return = min(min_return, return_prices[i])
        min_cost = min(min_cost, departure[i] + min_return)

    return min_cost

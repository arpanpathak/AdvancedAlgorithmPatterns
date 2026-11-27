def min_moves(nums: list[int]) -> int:
    min_val = min(nums)
    return sum(num - min_val for num in nums)

def arithmetic_triplets(nums: list[int], diff: int) -> int:
    seen = set(nums)
    count = 0

    for x in nums:
        if (x - diff) in seen and (x - 2 * diff) in seen:
            count += 1

    return count

def num_identical_pairs(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     number of equal pairs
    """
    pairs = 0
    counts = {}

    for num in nums:
        pairs += counts.get(num, 0)
        counts[num] = counts.get(num, 0) + 1

    return pairs

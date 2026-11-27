def max_operations(nums: list[int], k: int) -> int:
    """
    @param nums: input array
    @param k:    target sum
    @return:     max number of pairs
    """
    counts = {}
    pairs = 0

    for num in nums:
        complement = k - num
        if counts.get(complement, 0) > 0:
            pairs += 1
            counts[complement] -= 1        # consume
        else:
            counts[num] = counts.get(num, 0) + 1   # stash

    return pairs

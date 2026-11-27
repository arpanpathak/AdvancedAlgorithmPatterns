def subset_xor_sum(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     sum of XOR totals over all subsets
    """
    result = 0

    for num in nums:
        result |= num                  # which bits appear at all

    return result << (len(nums) - 1)   # each is set in 2^(n-1) subsets

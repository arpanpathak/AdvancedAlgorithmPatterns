def subarrays_div_by_k(nums: list[int], k: int) -> int:
    """
    @param nums: input array (may be negative)
    @param k:    divisor
    @return:     number of contiguous subarrays with sum divisible by k
    """
    freq = {0: 1}                    # the empty prefix (remainder 0)
    count = 0
    total = 0

    for num in nums:
        total += num
        rem = total % k              # Python's % is already floored
        count += freq.get(rem, 0)
        freq[rem] = freq.get(rem, 0) + 1

    return count

def jump(nums: list[int]) -> int:
    """
    @param nums: nums[i] = max jump length from index i
    @return:     minimum number of jumps to reach the last index
    """
    jumps = current_end = farthest = 0

    for i, jump in enumerate(nums[:-1]):       # last index need not extend
        farthest = max(farthest, i + jump)     # best reach within this layer

        if i == current_end:                   # current layer exhausted: take a jump
            jumps += 1
            current_end = farthest             # boundary of the next layer

    return jumps

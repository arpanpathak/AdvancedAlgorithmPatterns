def minimum_replacement(nums: list[int]) -> int:
    """
    @param nums: input array (mutated)
    @return:     min splitting operations
    """
    answer = 0

    for i in range(len(nums) - 2, -1, -1):
        if nums[i] <= nums[i + 1]:
            continue

        pieces = (nums[i] + nums[i + 1] - 1) // nums[i + 1]
        answer += pieces - 1
        nums[i] = nums[i] // pieces

    return answer

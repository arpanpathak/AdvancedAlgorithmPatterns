def sorted_squares(nums: list[int]) -> list[int]:
    """
    @param nums: sorted array (may have negatives)
    @return:     sorted squares
    """
    result = [0] * len(nums)
    left, right = 0, len(nums) - 1

    for index in range(len(nums) - 1, -1, -1):
        if abs(nums[left]) > abs(nums[right]):
            result[index] = nums[left] * nums[left]
            left += 1
        else:
            result[index] = nums[right] * nums[right]
            right -= 1

    return result

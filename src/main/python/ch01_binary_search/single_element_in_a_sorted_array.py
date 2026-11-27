def single_non_duplicate(nums: list[int]) -> int:
    """
    @param nums: the sorted array where every value repeats twice except one
    @return:     the value that appears exactly once
    """
    low, high = 0, len(nums) - 1

    while low < high:
        mid = low + (high - low) // 2
        if mid % 2 == 1:
            mid -= 1                       # make mid even
        if nums[mid] == nums[mid + 1]:
            low = mid + 2                  # pair intact -> right side
        else:
            high = mid                     # pair broken -> at or left

    return nums[low]

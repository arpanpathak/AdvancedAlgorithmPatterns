def sort_colors(nums: list[int]) -> None:
    """
    @param nums: array of 0s, 1s, 2s (sorted in place, one pass)
    """
    low, high, i = 0, len(nums) - 1, 0

    while i <= high:
        if nums[i] == 0:
            nums[i], nums[low] = nums[low], nums[i]   # move the 0 into the left region
            i += 1
            low += 1
        elif nums[i] == 1:
            i += 1                                    # already home
        else:
            nums[i], nums[high] = nums[high], nums[i] # move the 2 right; i stays
            high -= 1

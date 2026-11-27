def search(nums: list[int], target: int) -> int:
    """
    @param nums:   the rotated sorted array (distinct values)
    @param target: the value to find
    @return:       the index of target, or -1 if it is absent
    """
    start, end = 0, len(nums) - 1

    while start <= end:
        mid = start + (end - start) // 2
        if nums[mid] == target:
            return mid

        if nums[start] <= nums[mid]:            # left half sorted
            if nums[start] <= target < nums[mid]:
                end = mid - 1
            else:
                start = mid + 1
        else:                                   # right half sorted
            if nums[mid] < target <= nums[end]:
                start = mid + 1
            else:
                end = mid - 1

    return -1

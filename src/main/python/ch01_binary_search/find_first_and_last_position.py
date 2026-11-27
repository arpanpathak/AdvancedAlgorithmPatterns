def search_range(nums: list[int], target: int) -> list[int]:
    """
    @param nums:   the sorted array (may contain duplicates)
    @param target: the value whose range of occurrences to find
    @return:       [firstIndex, lastIndex], or [-1, -1] if target is absent
    """
    first = binary_search(nums, target, find_first=True)
    if first == -1:
        return [-1, -1]
    last = binary_search(nums, target, find_first=False)
    return [first, last]

def binary_search(nums: list[int], target: int, find_first: bool) -> int:
    """
    @param nums:       the sorted array
    @param target:     the value to locate
    @param find_first: True for leftmost occurrence, False for rightmost
    @return:           the requested boundary index, or -1 if absent
    """
    left, right, result = 0, len(nums) - 1, -1

    while left <= right:
        mid = left + (right - left) // 2
        if nums[mid] == target:
            result = mid
            if find_first:
                right = mid - 1
            else:
                left = mid + 1
        elif nums[mid] < target:
            left = mid + 1
        else:
            right = mid - 1

    return result

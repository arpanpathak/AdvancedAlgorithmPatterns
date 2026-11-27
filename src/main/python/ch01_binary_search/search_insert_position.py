def search_insert(nums: list[int], target: int) -> int:
    """
    @param nums:   the sorted array of distinct integers
    @param target: the value to find or insert
    @return:       the index of target if present, else the index where it would be inserted
    """
    start, end = 0, len(nums)         # end is exclusive (append sentinel)

    while start < end:
        mid = start + (end - start) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] > target:
            end = mid
        else:
            start = mid + 1

    return start

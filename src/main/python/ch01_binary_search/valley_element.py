def find_valley(nums: list[int]) -> int:
    """
    @param nums: the input array (boundaries treated as +infinity)
    @return:     the value of any valley element, or -1 if nums is empty
    """
    if not nums:
        return -1
    left, right = 0, len(nums)

    while left < right:
        mid = left + (right - left) // 2
        left_neighbor  = nums[mid - 1] if mid > 0 else float("inf")
        right_neighbor = nums[mid + 1] if mid < len(nums) - 1 else float("inf")
        if nums[mid] < left_neighbor and nums[mid] < right_neighbor:
            return nums[mid]
        if nums[mid] > right_neighbor:
            left = mid + 1
        else:
            right = mid

    return -1

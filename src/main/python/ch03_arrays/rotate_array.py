def rotate(nums: list[int], k: int) -> None:
    """
    @param nums: array to rotate (in place)
    @param k:    steps to rotate right
    """
    n = len(nums)
    k %= n                                  # effective shift

    nums.reverse()
    nums[:k] = reversed(nums[:k])
    nums[k:] = reversed(nums[k:])

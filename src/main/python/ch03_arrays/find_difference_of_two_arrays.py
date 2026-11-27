def find_difference(nums1: list[int], nums2: list[int]) -> list[list[int]]:
    """
    @param nums1: first array
    @param nums2: second array
    @return:      [only in 1, only in 2]
    """
    s1, s2 = set(nums1), set(nums2)
    return [list(s1 - s2), list(s2 - s1)]

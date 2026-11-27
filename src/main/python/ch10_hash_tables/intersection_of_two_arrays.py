def intersection(nums1: list[int], nums2: list[int]) -> list[int]:
    """
    @param nums1: first array
    @param nums2: second array
    @return:      distinct common values
    """
    return list(set(nums1) & set(nums2))

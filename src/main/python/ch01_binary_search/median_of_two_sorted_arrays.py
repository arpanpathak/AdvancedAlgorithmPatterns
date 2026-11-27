def find_median_sorted_arrays(nums1: list[int], nums2: list[int]) -> float:
    """
    @param nums1: the first sorted array (may be empty)
    @param nums2: the second sorted array (may be empty)
    @return:      the median of the combined sorted sequence
    """
    if len(nums1) > len(nums2):
        return find_median_sorted_arrays(nums2, nums1)   # search the smaller array

    m, n = len(nums1), len(nums2)
    start, end = 0, m
    import sys
    NEG, POS = -sys.maxsize - 1, sys.maxsize

    while start <= end:
        partition_x = (start + end) // 2
        partition_y = (m + n + 1) // 2 - partition_x

        left_x  = nums1[partition_x - 1] if partition_x - 1 >= 0 else NEG
        right_x = nums1[partition_x] if partition_x < m else POS
        left_y  = nums2[partition_y - 1] if partition_y - 1 >= 0 else NEG
        right_y = nums2[partition_y] if partition_y < n else POS

        if left_x <= right_y and left_y <= right_x:
            if (m + n) % 2 == 0:
                return (max(left_x, left_y) + min(right_x, right_y)) / 2.0

            return float(max(left_x, left_y))
        if left_x > right_y:
            end = partition_x - 1
        else:
            start = partition_x + 1

    return -1.0

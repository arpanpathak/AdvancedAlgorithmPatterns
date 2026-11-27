def merge(nums1: list[int], m: int, nums2: list[int], n: int) -> None:
    """
    @param nums1: destination (length m+n, first m valid)
    @param m:     valid length of nums1
    @param nums2: source (sorted)
    @param n:     length of nums2
    """
    x, y, ptr = m - 1, n - 1, m + n - 1

    while x >= 0 and y >= 0:                       # fill from the back
        if nums1[x] > nums2[y]:
            nums1[ptr] = nums1[x]
            x -= 1
        else:
            nums1[ptr] = nums2[y]
            y -= 1
        ptr -= 1

    while y >= 0:                                  # nums2 leftovers
        nums1[ptr] = nums2[y]
        y -= 1
        ptr -= 1

def find_kth_positive(arr: list[int], k: int) -> int:
    """
    @param arr: the strictly increasing array of positive integers
    @param k:   the ordinal (1-based) of the missing positive integer to return
    @return:    the k-th missing positive integer
    """
    left, right = 0, len(arr)

    while left < right:
        mid = left + (right - left) // 2
        missing = arr[mid] - (mid + 1)     # missing positives before index mid
        if missing < k:
            left = mid + 1
        else:
            right = mid

    return left + k

def find_closest_elements(arr: list[int], k: int, x: int) -> list[int]:
    """
    @param arr: the sorted array to search in
    @param k:   the number of closest elements to return
    @param x:   the target value to be close to
    @return:    the k closest elements, in sorted order
    """
    left, right = 0, len(arr) - k

    while left < right:
        mid = left + (right - left) // 2
        # arr[mid + k] closer to x than arr[mid]? Then shift the window right.
        if x - arr[mid] > arr[mid + k] - x:
            left = mid + 1
        else:
            right = mid

    return arr[left:left + k]

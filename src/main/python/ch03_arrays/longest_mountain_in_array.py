def longest_mountain(arr: list[int]) -> int:
    """
    @param arr: input array
    @return:    longest mountain length
    """
    best = 0
    i = 1

    while i < len(arr) - 1:
        if arr[i - 1] < arr[i] and arr[i] > arr[i + 1]:
            left, right = i - 1, i + 1

            while left > 0 and arr[left - 1] < arr[left]:
                left -= 1
            while right < len(arr) - 1 and arr[right] > arr[right + 1]:
                right += 1

            best = max(best, right - left + 1)
            i = right
        else:
            i += 1

    return best

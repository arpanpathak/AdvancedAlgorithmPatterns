def merge_sort(arr: list[int]) -> list[int]:
    """
    @param arr: array to sort
    @return:    sorted array (new list; the recursive flavor)
    """
    if len(arr) < 2:
        return arr
    mid = len(arr) // 2

    left = merge_sort(arr[:mid])       # sort left half
    right = merge_sort(arr[mid:])      # sort right half

    merged = []
    i = j = 0

    while i < len(left) and j < len(right):      # two-pointer compare-and-advance
        if left[i] <= right[j]:
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged

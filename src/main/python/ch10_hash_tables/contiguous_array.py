def find_max_length(nums: list[int]) -> int:
    """
    @param nums: binary array
    @return:     longest balanced subarray length
    """
    first = {0: -1}
    total = best = 0

    for i, num in enumerate(nums):
        total += -1 if num == 0 else 1

        if total in first:
            best = max(best, i - first[total])
        else:
            first[total] = i

    return best

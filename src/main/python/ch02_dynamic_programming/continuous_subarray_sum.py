def check_subarray_sum(nums: list[int], k: int) -> bool:
    """
    @param nums: input array
    @param k:    modulus
    @return:     true iff a length >= 2 multiple-of-k subarray exists
    """
    first = {0: -1}
    total = 0

    for i, num in enumerate(nums):
        total = (total + num) % k

        if total in first:
            if i - first[total] >= 2:
                return True
        else:
            first[total] = i

    return False

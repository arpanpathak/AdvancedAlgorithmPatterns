def contains_nearby_duplicate(nums: list[int], k: int) -> bool:
    """
    @param nums: input array
    @param k:    max allowed distance between equal values
    @return:     true iff some value repeats within distance k
    """
    last = {}                                    # value -> most recent index

    for i, num in enumerate(nums):
        if num in last and i - last[num] <= k:
            return True
        last[num] = i

    return False

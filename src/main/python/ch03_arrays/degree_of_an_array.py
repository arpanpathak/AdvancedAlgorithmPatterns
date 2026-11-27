def find_shortest_sub_array(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     smallest subarray with the array's degree
    """
    first, count = {}, {}
    degree = 0
    length = 0

    for i, num in enumerate(nums):
        first.setdefault(num, i)
        freq = count.get(num, 0) + 1
        count[num] = freq

        if freq > degree:
            degree = freq
            length = i - first[num] + 1
        elif freq == degree:
            length = min(length, i - first[num] + 1)

    return length

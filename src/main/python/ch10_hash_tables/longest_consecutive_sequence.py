def longest_consecutive(nums: list[int]) -> int:
    """
    @param nums: unsorted integer array
    @return:     length of the longest run of consecutive integers
    """
    s = set(nums)
    max_length = 0

    for x in nums:
        if x - 1 in s:                  # x is mid-run: skip, its start will count it
            continue

        length = 1

        while x + length in s:          # extend the run forward
            length += 1
        max_length = max(max_length, length)

    return max_length

def move_zeroes(nums: list[int]) -> None:
    """
    @param nums: the array to modify in place
                 (mutated so all zeros are moved to the end)
    """
    write = 0

    for read, value in enumerate(nums):
        if value != 0:
            nums[write] = value          # compact kept elements
            write += 1
    while write < len(nums):
        nums[write] = 0                  # zero-fill the tail
        write += 1

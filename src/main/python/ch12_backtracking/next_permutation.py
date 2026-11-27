def next_permutation(nums: list[int]) -> None:
    """
    @param nums: array to advance to its next permutation (in place)
    """
    pivot = -1

    for i in range(len(nums) - 2, -1, -1):         # find the rightmost ascent
        if nums[i] < nums[i + 1]:
            pivot = i
            break

    if pivot < 0:                                  # maximal: wrap
        nums.reverse()
        return

    swap_idx = len(nums) - 1

    while nums[swap_idx] <= nums[pivot]:           # smallest larger element
        swap_idx -= 1
    nums[pivot], nums[swap_idx] = nums[swap_idx], nums[pivot]

    nums[pivot + 1:] = reversed(nums[pivot + 1:])  # suffix ascending

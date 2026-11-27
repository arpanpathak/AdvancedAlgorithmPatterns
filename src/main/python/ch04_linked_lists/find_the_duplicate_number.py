def find_duplicate(nums: list[int]) -> int:
    """
    @param nums: length n+1, values in [1, n], exactly one duplicate
    @return:     the duplicate value
    """
    slow = fast = nums[0]

    while True:                            # phase 1: meet inside the cycle
        slow = nums[slow]
        fast = nums[nums[fast]]
        if slow == fast:
            break

    slow = nums[0]                         # phase 2: walk to the cycle entry

    while slow != fast:
        slow = nums[slow]
        fast = nums[fast]

    return slow

def find132pattern(nums: list[int]) -> bool:
    """
    @param nums: input array
    @return:     true iff a 132 pattern exists
    """
    stack = []
    third = float("-inf")

    for num in reversed(nums):
        if num < third:
            return True

        while stack and num > stack[-1]:
            third = stack.pop()

        stack.append(num)

    return False

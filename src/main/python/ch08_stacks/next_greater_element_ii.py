def next_greater_elements(nums: list[int]) -> list[int]:
    """
    @param nums: circular array
    @return:     next greater element for each index, -1 if none
    """
    n = len(nums)
    result = [-1] * n
    stack = []                                   # indices of unresolved elements

    for i in range(2 * n):
        cur = nums[i % n]

        while stack and nums[stack[-1]] < cur:
            result[stack.pop()] = cur
        if i < n:
            stack.append(i)                      # push only first-pass indices

    return result

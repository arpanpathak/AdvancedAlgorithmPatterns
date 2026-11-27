def minimum_operations(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     min operations (each decrements a subarray by 1)
    """
    stack = []
    result = 0

    for a in nums:
        while stack and stack[-1] > a:
            top = stack.pop()
            prev = stack[-1] if stack else 0
            result += top - prev

        if not stack or stack[-1] < a:
            stack.append(a)

    while stack:
        top = stack.pop()
        prev = stack[-1] if stack else 0
        result += top - prev

    return result

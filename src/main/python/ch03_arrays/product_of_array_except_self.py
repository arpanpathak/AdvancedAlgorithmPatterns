def product_except_self(nums: list[int]) -> list[int]:
    """
    @param nums: input array
    @return:     answer[i] = product of all elements except nums[i] (no division)
    """
    n = len(nums)
    answer = [1] * n

    prefix = 1                                 # left pass

    for i in range(n):
        answer[i] = prefix
        prefix *= nums[i]

    suffix = 1                                 # right pass

    for i in range(n - 1, -1, -1):
        answer[i] *= suffix
        suffix *= nums[i]

    return answer

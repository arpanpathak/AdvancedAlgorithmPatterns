def sub_array_ranges(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     sum of (max - min) over subarrays
    """
    n = len(nums)

    def calculate(for_min: bool) -> int:
        stack = []
        total = 0

        for i in range(n + 1):
            curr = nums[i] if i < n else (float("-inf") if for_min else float("inf"))

            while stack and (curr < nums[stack[-1]] if for_min else curr > nums[stack[-1]]):
                mid = stack.pop()
                left = stack[-1] if stack else -1
                right = i
                total += nums[mid] * (mid - left) * (right - mid)

            stack.append(i)

        return total

    return calculate(True) + calculate(False)

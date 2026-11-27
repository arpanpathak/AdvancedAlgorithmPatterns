def four_sum(nums: list[int], target: int) -> list[list[int]]:
    """
    @param nums:   input array
    @param target: target sum
    @return:       all quadruplets
    """
    nums.sort()

    def k_sum(start: int, k: int, target: int) -> list[list[int]]:
        if start == len(nums) or nums[start] * k > target or target > nums[-1] * k:
            return []

        if k == 2:
            result = []
            left, right = start, len(nums) - 1

            while left < right:
                s = nums[left] + nums[right]
                if s < target:
                    left += 1
                elif s > target:
                    right -= 1
                else:
                    result.append([nums[left], nums[right]])
                    left += 1
                    right -= 1

                    while left < right and nums[left] == nums[left - 1]: left += 1
                    while left < right and nums[right] == nums[right + 1]: right -= 1

            return result

        result = []

        for i in range(start, len(nums)):
            if i > start and nums[i] == nums[i - 1]:
                continue
            for sub in k_sum(i + 1, k - 1, target - nums[i]):
                result.append([nums[i]] + sub)

        return result

    return k_sum(0, 4, target)

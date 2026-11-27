class MaximumSumOfDistinctSubarraysWithLengthK:
    def maximum_subarray_sum(self, nums: list[int], k: int) -> int:
        if len(nums) < k:
            return 0

        window: set[int] = set()
        window_sum = 0
        max_sum = 0
        window_start = 0

        for num in nums:
            while num in window or len(window) == k:
                left_val = nums[window_start]
                window.remove(left_val)
                window_sum -= left_val
                window_start += 1

            window_sum += num
            window.add(num)

            if len(window) == k:
                max_sum = max(max_sum, window_sum)

        return max_sum

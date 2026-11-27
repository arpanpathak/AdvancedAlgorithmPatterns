from collections import deque

class LongestContinuousSubarrayWithAbsoluteDifferenceLessThanOrEqualToLimit:
    def longest_subarray(self, nums: list[int], limit: int) -> int:
        max_q: deque[int] = deque()
        min_q: deque[int] = deque()

        left = 0
        result = 0

        for right, val in enumerate(nums):
            while max_q and val > max_q[-1]:
                max_q.pop()
            max_q.append(val)

            while min_q and val < min_q[-1]:
                min_q.pop()
            min_q.append(val)

            while max_q[0] - min_q[0] > limit:
                if max_q[0] == nums[left]:
                    max_q.popleft()
                if min_q[0] == nums[left]:
                    min_q.popleft()
                left += 1

            result = max(result, right - left + 1)

        return result

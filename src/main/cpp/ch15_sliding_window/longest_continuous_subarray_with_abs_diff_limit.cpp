#include <algorithm>
#include <deque>
#include <vector>

class LongestContinuousSubarrayWithAbsoluteDifferenceLessThanOrEqualToLimit {
public:
    int longestSubarray(const std::vector<int>& nums, int limit) {
        std::deque<int> maxQueue;
        std::deque<int> minQueue;

        int left = 0;
        int result = 0;

        for (int right = 0; right < static_cast<int>(nums.size()); right++) {
            while (!maxQueue.empty() && nums[right] > maxQueue.back()) {
                maxQueue.pop_back();
            }
            maxQueue.push_back(nums[right]);

            while (!minQueue.empty() && nums[right] < minQueue.back()) {
                minQueue.pop_back();
            }
            minQueue.push_back(nums[right]);

            while (maxQueue.front() - minQueue.front() > limit) {
                if (maxQueue.front() == nums[left]) maxQueue.pop_front();
                if (minQueue.front() == nums[left]) minQueue.pop_front();
                left++;
            }

            result = std::max(result, right - left + 1);
        }

        return result;
    }
};

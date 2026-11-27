#include <vector>
#include <algorithm>

class FourSum {
    std::vector<std::vector<int>> kSum(std::vector<int>& nums, long target, int start, int k) {
        std::vector<std::vector<int>> result;

        if (start == (int)nums.size() || nums[start] * (long)k > target ||
            target > nums.back() * (long)k) return result;

        if (k == 2) {
            int left = start, right = nums.size() - 1;

            while (left < right) {
                long sum = (long)nums[left] + nums[right];
                if (sum < target) left++;
                else if (sum > target) right--;
                else {
                    result.push_back({nums[left], nums[right]});
                    left++; right--;

                    while (left < right && nums[left] == nums[left - 1]) left++;
                    while (left < right && nums[right] == nums[right + 1]) right--;
                }
            }

            return result;
        }

        for (int i = start; i < (int)nums.size(); i++) {
            if (i > start && nums[i] == nums[i - 1]) continue;

            for (auto& sub : kSum(nums, target - nums[i], i + 1, k - 1)) {
                sub.insert(sub.begin(), nums[i]);
                result.push_back(sub);
            }
        }

        return result;
    }

public:
    /**
     * @param nums   input array
     * @param target target sum
     * @return       all quadruplets
     */
    std::vector<std::vector<int>> fourSum(std::vector<int>& nums, int target) {
        std::sort(nums.begin(), nums.end());
        return kSum(nums, target, 0, 4);
    }
};

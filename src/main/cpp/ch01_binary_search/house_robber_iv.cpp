#include <vector>
#include <algorithm>

class HouseRobberIV {
public:
    /**
     * @param nums the money in each house
     * @param k    the exact number of non-adjacent houses to rob
     * @return     the minimum possible maximum amount robbed from any single house
     */
    int minCapability(const std::vector<int>& nums, int k) {
        auto [lo, hi] = std::minmax_element(nums.begin(), nums.end());
        int left = *lo, right = *hi;

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (canRob(nums, mid, k)) right = mid;
            else left = mid + 1;
        }

        return left;
    }

private:
    /**
     * @param nums the house values
     * @param cap  the capability ceiling being tested
     * @param k    the number of houses required
     * @return     true iff greedy can pick >= k non-adjacent houses with value <= cap
     */
    bool canRob(const std::vector<int>& nums, int cap, int k) {
        int robbed = 0;

        for (int i = 0; i < (int)nums.size(); i++) {
            if (nums[i] <= cap) { robbed++; i++; }
        }

        return robbed >= k;
    }
};

#include <vector>
#include <algorithm>
#include <cstdlib>

class ClosestSubsequenceSum {
    std::vector<int> generate(std::vector<int>& nums, int start, int end) {
        std::vector<int> sums;
        int count = end - start;

        for (int mask = 0; mask < (1 << count); mask++) {
            int sum = 0;

            for (int i = 0; i < count; i++) {
                if (mask & (1 << i)) sum += nums[start + i];
            }
            sums.push_back(sum);
        }

        return sums;
    }

public:
    /**
     * @param nums input array
     * @param goal target sum
     * @return     min |subsequence sum - goal|
     */
    int minAbsDifference(std::vector<int>& nums, int goal) {
        int n = nums.size();
        auto left = generate(nums, 0, n / 2);
        auto right = generate(nums, n / 2, n);
        std::sort(right.begin(), right.end());

        int best = INT_MAX;

        for (int l : left) {
            int target = goal - l;
            int idx = std::lower_bound(right.begin(), right.end(), target) - right.begin();

            for (int c = idx - 1; c <= idx + 1; c++) {
                if (c >= 0 && c < (int)right.size()) {
                    best = std::min(best, std::abs(goal - (l + right[c])));
                }
            }
        }

        return best;
    }
};

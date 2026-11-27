#include <unordered_set>
#include <vector>

class MaximumErasureValue {
public:
    /**
     * @param nums input array
     * @return     max sum of a subarray with all distinct elements
     */
    int maximumUniqueSubarray(std::vector<int>& nums) {
        std::unordered_set<int> set;
        int sum = 0, start = 0, best = 0;

        for (int num : nums) {
            while (set.count(num)) {               // shrink past the duplicate
                sum -= nums[start];
                set.erase(nums[start++]);
            }
            sum += num;
            best = std::max(best, sum);
            set.insert(num);
        }

        return best;
    }
};

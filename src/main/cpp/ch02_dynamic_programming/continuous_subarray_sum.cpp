#include <vector>
#include <unordered_set>

class ContinuousSubarraySum {
public:
    /**
     * @param nums input array
     * @param k    modulus
     * @return     true iff a length >= 2 multiple-of-k subarray exists
     */
    bool checkSubarraySum(std::vector<int>& nums, int k) {
        std::unordered_set<int> seen;
        int sum = 0, prev = 0;

        for (int num : nums) {
            prev = sum;
            sum = (sum + num) % k;

            if (seen.count(sum)) return true;
            seen.insert(prev);
        }

        return false;
    }
};

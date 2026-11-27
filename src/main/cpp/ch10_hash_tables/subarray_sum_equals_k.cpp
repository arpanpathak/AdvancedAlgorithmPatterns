#include <unordered_map>
#include <vector>

class SubarraySumEqualsK {
public:
    /**
     * @param nums input array (may contain negatives)
     * @param k    target subarray sum
     * @return     number of contiguous subarrays with sum == k
     */
    int subarraySum(std::vector<int>& nums, int k) {
        std::unordered_map<int, int> freq;
        freq[0] = 1;                          // the empty prefix

        int count = 0, sum = 0;

        for (int num : nums) {
            sum += num;
            count += freq[sum - k];           // earlier prefixes completing a k-sum window
            freq[sum]++;
        }

        return count;
    }
};

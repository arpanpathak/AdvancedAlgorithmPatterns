#include <unordered_map>
#include <vector>

class SubarraySumsDivisibleByK {
public:
    /**
     * @param nums input array (may be negative)
     * @param k    divisor
     * @return     number of contiguous subarrays with sum divisible by k
     */
    int subarraysDivByK(std::vector<int>& nums, int k) {
        std::unordered_map<int, int> freq;
        freq[0] = 1;                                 // the empty prefix (remainder 0)

        int sum = 0, count = 0;

        for (int num : nums) {
            sum += num;
            int rem = ((sum % k) + k) % k;           // normalize negative remainders
            count += freq[rem];
            freq[rem]++;
        }

        return count;
    }
};

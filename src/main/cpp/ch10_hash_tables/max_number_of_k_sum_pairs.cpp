#include <vector>
#include <unordered_map>

class MaxNumberOfKSumPairs {
public:
    /**
     * @param nums input array
     * @param k    target sum
     * @return     max number of pairs
     */
    int maxOperations(std::vector<int>& nums, int k) {
        std::unordered_map<int, int> map;
        int count = 0;

        for (int num : nums) {
            int complement = k - num;
            if (map[complement] > 0) {
                count++;
                map[complement]--;          // consume
            } else {
                map[num]++;                 // stash
            }
        }

        return count;
    }
};

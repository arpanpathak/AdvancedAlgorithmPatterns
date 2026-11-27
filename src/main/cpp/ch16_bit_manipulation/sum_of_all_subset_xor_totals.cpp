#include <vector>

class SumOfAllSubsetXorTotals {
public:
    /**
     * @param nums input array
     * @return     sum of XOR totals over all subsets
     */
    int subsetXORSum(std::vector<int>& nums) {
        int result = 0;

        for (int num : nums) result |= num;        // which bits appear at all
        return result << (nums.size() - 1);        // each is set in 2^(n-1) subsets
    }
};

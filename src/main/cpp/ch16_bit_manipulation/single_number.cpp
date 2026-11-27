#include <vector>

class SingleNumber {
public:
    /**
     * @param nums every element appears twice except one
     * @return     the element that appears once
     */
    int singleNumber(std::vector<int>& nums) {
        int xorSum = 0;

        for (int num : nums) xorSum ^= num;       // pairs cancel, singleton survives
        return xorSum;
    }
};

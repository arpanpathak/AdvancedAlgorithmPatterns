#include <vector>

class SingleNumberIII {
public:
    /**
     * @param nums every element appears twice except two
     * @return     the two elements that appear once
     */
    std::vector<int> singleNumber(std::vector<int>& nums) {
        int xorSum = 0;

        for (int num : nums) xorSum ^= num;        // a xor b

        int lowbit = xorSum & -xorSum;             // rightmost set bit where a and b differ
        int a = 0, b = 0;

        for (int num : nums) {
            if (num & lowbit) a ^= num;            // group with the bit set
            else b ^= num;                         // group without it
        }

        return {a, b};
    }
};

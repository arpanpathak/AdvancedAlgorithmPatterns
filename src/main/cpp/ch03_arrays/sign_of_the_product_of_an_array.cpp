#include <vector>

class SignOfTheProductOfAnArray {
public:
    /**
     * @param nums input array
     * @return     sign of the product (1, -1, 0)
     */
    int arraySign(std::vector<int>& nums) {
        int negatives = 0;

        for (int num : nums) {
            if (num == 0) return 0;
            if (num < 0) negatives++;
        }

        return negatives % 2 == 0 ? 1 : -1;
    }
};

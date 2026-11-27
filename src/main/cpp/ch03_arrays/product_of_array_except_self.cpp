#include <vector>

class ProductOfArrayExceptSelf {
public:
    /**
     * @param nums input array
     * @return     answer[i] = product of all elements except nums[i] (no division)
     */
    std::vector<int> productExceptSelf(std::vector<int>& nums) {
        int n = nums.size();
        std::vector<int> answer(n);

        int prefix = 1;                              // left pass

        for (int i = 0; i < n; i++) {
            answer[i] = prefix;
            prefix *= nums[i];
        }

        int suffix = 1;                              // right pass

        for (int i = n - 1; i >= 0; i--) {
            answer[i] *= suffix;
            suffix *= nums[i];
        }

        return answer;
    }
};

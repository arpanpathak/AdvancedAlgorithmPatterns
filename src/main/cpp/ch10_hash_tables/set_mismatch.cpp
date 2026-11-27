#include <vector>

class SetMismatch {
public:
    /**
     * @param nums array with one duplicate
     * @return     [duplicate, missing]
     */
    std::vector<int> findErrorNums(std::vector<int>& nums) {
        int n = nums.size();
        std::vector<bool> seen(n + 1, false);
        int duplicate = 0;
        long long actual = 0;

        for (int num : nums) {
            if (seen[num]) duplicate = num;
            seen[num] = true;
            actual += num;
        }

        long long expected = (long long)n * (n + 1) / 2;
        return {duplicate, (int)(expected - (actual - duplicate))};
    }
};

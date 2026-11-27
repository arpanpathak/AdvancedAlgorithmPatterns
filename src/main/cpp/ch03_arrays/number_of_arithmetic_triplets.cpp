#include <unordered_set>
#include <vector>

class NumberOfArithmeticTriplets {
public:
    int arithmeticTriplets(const std::vector<int>& nums, int diff) {
        std::unordered_set<int> seen(nums.begin(), nums.end());
        int count = 0;

        for (int x : nums) {
            if (seen.count(x - diff) && seen.count(x - 2 * diff)) {
                count++;
            }
        }

        return count;
    }
};

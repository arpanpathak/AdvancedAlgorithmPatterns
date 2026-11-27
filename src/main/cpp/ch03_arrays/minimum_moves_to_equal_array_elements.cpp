#include <algorithm>
#include <vector>

class MinimumMovesToEqualArrayElements {
public:
    int minMoves(const std::vector<int>& nums) {
        if (nums.empty()) {
            return 0;
        }

        int minVal = *std::min_element(nums.begin(), nums.end());
        int moves = 0;

        for (int num : nums) {
            moves += num - minVal;
        }

        return moves;
    }
};

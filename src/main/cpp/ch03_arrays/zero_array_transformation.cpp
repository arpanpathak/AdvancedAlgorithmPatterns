#include <vector>

class ZeroArrayTransformation {
public:
    /**
     * @param nums    target array
     * @param queries [l, r] decrement ranges
     * @return        true iff nums can be zeroed
     */
    bool isZeroArray(std::vector<int>& nums, std::vector<std::vector<int>>& queries) {
        int n = nums.size();
        std::vector<int> diff(n + 1, 0);

        for (auto& q : queries) {
            diff[q[0]]++;
            if (q[1] + 1 < n) diff[q[1] + 1]--;
        }

        int total = 0;

        for (int i = 0; i < n; i++) {
            total += diff[i];
            if (total < nums[i]) return false;
        }

        return true;
    }
};

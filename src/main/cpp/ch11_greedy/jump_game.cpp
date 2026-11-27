#include <vector>

class JumpGame {
public:
    /**
     * @param nums nums[i] = max jump length from index i
     * @return     true iff index n-1 is reachable from index 0
     */
    bool canJump(std::vector<int>& nums) {
        int maxReach = 0;

        for (int i = 0; i <= maxReach && i < (int)nums.size(); i++) {
            maxReach = std::max(maxReach, i + nums[i]);
            if (maxReach >= (int)nums.size() - 1) return true;
        }

        return false;
    }
};

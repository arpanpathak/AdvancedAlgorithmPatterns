#include <vector>

class JumpGameII {
public:
    /**
     * @param nums nums[i] = max jump length from index i
     * @return     minimum number of jumps to reach the last index
     */
    int jump(std::vector<int>& nums) {
        int jumps = 0, currentEnd = 0, farthest = 0;

        for (int i = 0; i < (int)nums.size() - 1; i++) {
            farthest = std::max(farthest, i + nums[i]);   // best reach within this layer

            if (i == currentEnd) {                        // current layer exhausted: take a jump
                jumps++;
                currentEnd = farthest;                     // boundary of the next layer
            }
        }

        return jumps;
    }
};

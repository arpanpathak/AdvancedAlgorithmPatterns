#include <vector>

class ContainerWithMostWater {
public:
    /**
     * @param height wall heights
     * @return      maximum water a pair of walls can hold
     */
    int maxArea(std::vector<int>& height) {
        int start = 0, end = height.size() - 1, best = 0;

        while (start < end) {
            best = std::max(best, std::min(height[start], height[end]) * (end - start));

            if (height[start] <= height[end]) start++;   // move the shorter wall
            else end--;
        }

        return best;
    }
};

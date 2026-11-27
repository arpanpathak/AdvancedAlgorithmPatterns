#include <vector>

class TrappingRainWater {
public:
    /**
     * @param height bar heights
     * @return      total water trapped
     */
    int trap(std::vector<int>& height) {
        int left = 0, right = height.size() - 1;
        int leftMax = 0, rightMax = 0, water = 0;

        while (left <= right) {
            if (height[left] <= height[right]) {
                water += std::max(0, leftMax - height[left]);
                leftMax = std::max(leftMax, height[left]);
                left++;
            } else {
                water += std::max(0, rightMax - height[right]);
                rightMax = std::max(rightMax, height[right]);
                right--;
            }
        }

        return water;
    }
};

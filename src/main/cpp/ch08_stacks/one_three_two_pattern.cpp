#include <vector>
#include <stack>

class OneThreeTwoPattern {
public:
    /**
     * @param nums input array
     * @return     true iff a 132 pattern exists
     */
    bool find132pattern(std::vector<int>& nums) {
        std::stack<int> stack;
        int third = INT_MIN;

        for (int i = nums.size() - 1; i >= 0; i--) {
            if (nums[i] < third) return true;

            while (!stack.empty() && nums[i] > stack.top()) {
                third = stack.top();
                stack.pop();
            }
            stack.push(nums[i]);
        }

        return false;
    }
};

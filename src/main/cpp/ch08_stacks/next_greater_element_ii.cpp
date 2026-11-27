#include <stack>
#include <vector>

class NextGreaterElementII {
public:
    /**
     * @param nums circular array
     * @return     next greater element for each index, -1 if none
     */
    std::vector<int> nextGreaterElements(std::vector<int>& nums) {
        int n = nums.size();
        std::vector<int> result(n, -1);
        std::stack<int> st;

        for (int i = 0; i < 2 * n; i++) {
            int cur = nums[i % n];

            while (!st.empty() && nums[st.top()] < cur) {
                result[st.top()] = cur;
                st.pop();
            }
            if (i < n) st.push(i);                   // push only first-pass indices
        }

        return result;
    }
};

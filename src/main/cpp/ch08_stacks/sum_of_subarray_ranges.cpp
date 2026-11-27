#include <vector>
#include <stack>

class SumOfSubarrayRanges {
    long long calculate(std::vector<int>& nums, bool forMin) {
        int n = nums.size();
        std::stack<int> st;
        long long total = 0;

        for (int i = 0; i <= n; i++) {
            long long curr = i < n ? nums[i] : (forMin ? LLONG_MIN : LLONG_MAX);

            while (!st.empty()) {
                int top = st.top();
                bool pop = forMin ? curr < nums[top] : curr > nums[top];
                if (!pop) break;

                int mid = st.top(); st.pop();
                int left = st.empty() ? -1 : st.top();
                total += (long long)nums[mid] * (mid - left) * (i - mid);
            }
            st.push(i);
        }

        return total;
    }

public:
    /**
     * @param nums input array
     * @return     sum of (max - min) over subarrays
     */
    long long subArrayRanges(std::vector<int>& nums) {
        return calculate(nums, true) + calculate(nums, false);
    }
};

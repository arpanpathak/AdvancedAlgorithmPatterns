#include <vector>
#include <stack>

class MinimumOperationsToConvertAllElementsToZero {
public:
    /**
     * @param nums input array
     * @return     min operations (each decrements a subarray by 1)
     */
    int minimumOperations(std::vector<int>& nums) {
        std::stack<int> st;
        int result = 0;

        for (int a : nums) {
            while (!st.empty() && st.top() > a) {
                int top = st.top(); st.pop();
                int prev = st.empty() ? 0 : st.top();
                result += top - prev;
            }
            if (st.empty() || st.top() < a) st.push(a);
        }

        while (!st.empty()) {
            int top = st.top(); st.pop();
            int prev = st.empty() ? 0 : st.top();
            result += top - prev;
        }

        return result;
    }
};

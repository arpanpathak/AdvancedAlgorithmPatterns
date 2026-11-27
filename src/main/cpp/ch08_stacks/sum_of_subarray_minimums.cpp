#include <vector>
#include <stack>

class SumOfSubarrayMinimums {
public:
    /**
     * @param arr input array
     * @return    sum of subarray minimums mod 1e9+7
     */
    int sumSubarrayMins(std::vector<int>& arr) {
        int n = arr.size();
        long long mod = 1e9 + 7;
        std::stack<int> st;
        std::vector<int> left(n), right(n);

        for (int i = 0; i < n; i++) {
            while (!st.empty() && arr[st.top()] >= arr[i]) st.pop();
            left[i] = st.empty() ? -1 : st.top();
            st.push(i);
        }

        while (!st.empty()) st.pop();
        for (int i = n - 1; i >= 0; i--) {
            while (!st.empty() && arr[st.top()] > arr[i]) st.pop();
            right[i] = st.empty() ? n : st.top();
            st.push(i);
        }

        long long sum = 0;

        for (int i = 0; i < n; i++) {
            sum = (sum + (long long)arr[i] * (i - left[i]) * (right[i] - i)) % mod;
        }

        return (int)sum;
    }
};

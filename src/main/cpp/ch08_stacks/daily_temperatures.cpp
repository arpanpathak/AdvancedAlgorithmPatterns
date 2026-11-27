#include <stack>
#include <vector>

class DailyTemperatures {
public:
    /**
     * @param temperatures daily temperatures
     * @return            days until a warmer day, 0 if none
     */
    std::vector<int> dailyTemperatures(std::vector<int>& temperatures) {
        std::vector<int> result(temperatures.size(), 0);
        std::stack<int> st;                          // indices of unresolved days

        for (int i = 0; i < (int)temperatures.size(); i++) {
            while (!st.empty() && temperatures[i] > temperatures[st.top()]) {
                int idx = st.top(); st.pop();
                result[idx] = i - idx;               // first warmer day is i
            }
            st.push(i);
        }

        return result;                               // leftovers already 0
    }
};

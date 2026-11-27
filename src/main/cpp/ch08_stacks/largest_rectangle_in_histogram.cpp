#include <algorithm>
#include <stack>
#include <vector>

class LargestRectangleInHistogram {
public:
    /**
     * @param heights bar heights
     * @return        area of the largest rectangle in the histogram
     */
    int largestRectangleArea(std::vector<int>& heights) {
        heights.push_back(0);                        // sentinel: pops every bar at the end
        std::stack<int> st;                          // indices, increasing heights
        int maxArea = 0;

        for (int i = 0; i < (int)heights.size(); i++) {
            while (!st.empty() && heights[st.top()] > heights[i]) {
                int h = heights[st.top()]; st.pop();
                int w = st.empty() ? i : i - st.top() - 1;
                maxArea = std::max(maxArea, h * w);
            }
            st.push(i);
        }

        return maxArea;
    }
};

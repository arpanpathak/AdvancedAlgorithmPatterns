#include <vector>
#include <stack>

class MaximalRectangle {
    int largestRectangleArea(std::vector<int>& heights) {
        std::stack<int> stack;
        int best = 0;

        for (int i = 0; i <= (int)heights.size(); i++) {
            int h = i == (int)heights.size() ? 0 : heights[i];

            while (!stack.empty() && heights[stack.top()] > h) {
                int height = heights[stack.top()]; stack.pop();
                int width = stack.empty() ? i : i - stack.top() - 1;
                best = std::max(best, height * width);
            }
            stack.push(i);
        }

        return best;
    }

public:
    /**
     * @param matrix binary matrix
     * @return       max all-1s rectangle area
     */
    int maximalRectangle(std::vector<std::vector<char>>& matrix) {
        if (matrix.empty()) return 0;

        int cols = matrix[0].size();
        std::vector<int> heights(cols, 0);
        int best = 0;

        for (auto& row : matrix) {
            for (int c = 0; c < cols; c++) {
                heights[c] = row[c] == '1' ? heights[c] + 1 : 0;
            }
            best = std::max(best, largestRectangleArea(heights));
        }

        return best;
    }
};

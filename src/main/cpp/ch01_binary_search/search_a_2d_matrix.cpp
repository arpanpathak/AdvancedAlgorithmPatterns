#include <vector>

class SearchA2dMatrix {
public:
    /**
     * @param matrix the m x n matrix, rows sorted and first-of-row > last-of-previous-row
     * @param target the value to find
     * @return       true iff target is present in the matrix
     */
    bool searchMatrix(const std::vector<std::vector<int>>& matrix, int target) {
        if (matrix.empty() || matrix[0].empty()) return false;
        int m = (int)matrix.size(), n = (int)matrix[0].size();
        int left = 0, right = m * n - 1;

        while (left <= right) {
            int mid = left + (right - left) / 2;
            int value = matrix[mid / n][mid % n];
            if (value == target) return true;
            if (value < target) left = mid + 1;
            else right = mid - 1;
        }

        return false;
    }
};

#include <vector>

class SearchA2DMatrixII {
public:
    /**
     * @param matrix row-and-column sorted matrix
     * @param target search value
     * @return       true iff found
     */
    bool searchMatrix(std::vector<std::vector<int>>& matrix, int target) {
        int row = matrix.size() - 1, col = 0;

        while (row >= 0 && col < matrix[0].size()) {
            if (matrix[row][col] == target) return true;
            else if (matrix[row][col] > target) row--;
            else col++;
        }

        return false;
    }
};

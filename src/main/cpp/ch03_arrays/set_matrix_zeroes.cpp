#include <vector>

class SetMatrixZeroes {
public:
    /**
     * @param matrix m x n matrix (zeroed in place, O(1) space)
     */
    void setZeroes(std::vector<std::vector<int>>& matrix) {
        bool firstRow = false, firstCol = false;

        for (int j = 0; j < (int)matrix[0].size(); j++) if (matrix[0][j] == 0) firstRow = true;
        for (auto& row : matrix) if (row[0] == 0) firstCol = true;

        for (int i = 1; i < (int)matrix.size(); i++) {        // mark with the lanes
            for (int j = 1; j < (int)matrix[0].size(); j++) {
                if (matrix[i][j] == 0) { matrix[i][0] = 0; matrix[0][j] = 0; }
            }
        }

        for (int i = 1; i < (int)matrix.size(); i++) {        // zero out by markers
            for (int j = 1; j < (int)matrix[0].size(); j++) {
                if (matrix[i][0] == 0 || matrix[0][j] == 0) matrix[i][j] = 0;
            }
        }

        if (firstRow) std::fill(matrix[0].begin(), matrix[0].end(), 0);
        if (firstCol) for (auto& row : matrix) row[0] = 0;
    }
};

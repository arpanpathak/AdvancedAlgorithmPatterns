#include <vector>
#include <algorithm>

class RotateImage {
public:
    /**
     * @param matrix the n x n matrix to rotate 90° clockwise in place
     */
    void rotate(std::vector<std::vector<int>>& matrix) {
        int n = (int)matrix.size();

        for (int i = 0; i < n; i++) {                 // transpose
            for (int j = i; j < n; j++) {
                std::swap(matrix[i][j], matrix[j][i]);
            }
        }

        for (int i = 0; i < n; i++) {                 // reverse each row
            std::reverse(matrix[i].begin(), matrix[i].end());
        }
    }
};

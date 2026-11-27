#include <vector>

class TransposeMatrix {
public:
    /**
     * @param matrix input matrix
     * @return       transposed matrix
     */
    std::vector<std::vector<int>> transpose(std::vector<std::vector<int>>& matrix) {
        int m = matrix.size(), n = matrix[0].size();
        std::vector<std::vector<int>> result(n, std::vector<int>(m));

        for (int i = 0; i < m; i++)
            for (int j = 0; j < n; j++)
                result[j][i] = matrix[i][j];
        return result;
    }
};

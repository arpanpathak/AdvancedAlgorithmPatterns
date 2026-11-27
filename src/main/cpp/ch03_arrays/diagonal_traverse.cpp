#include <vector>

class DiagonalTraverse {
public:
    /**
     * @param mat input matrix
     * @return    zigzag diagonal order
     */
    std::vector<int> findDiagonalOrder(std::vector<std::vector<int>>& mat) {
        int m = mat.size(), n = mat[0].size();
        std::vector<int> result(m * n);
        int idx = 0, r = 0, c = 0, dir = 1;              // 1 = up, -1 = down

        while (idx < m * n) {
            result[idx++] = mat[r][c];

            if (dir == 1) {
                if (c == n - 1) { r++; dir = -1; }
                else if (r == 0) { c++; dir = -1; }
                else { r--; c++; }
            } else {
                if (r == m - 1) { c++; dir = 1; }
                else if (c == 0) { r++; dir = 1; }
                else { r++; c--; }
            }
        }

        return result;
    }
};

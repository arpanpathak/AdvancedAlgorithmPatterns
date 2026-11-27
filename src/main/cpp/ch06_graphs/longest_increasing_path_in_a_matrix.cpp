#include <vector>
#include <algorithm>

class LongestIncreasingPathInAMatrix {
    int dfs(int i, int j, std::vector<std::vector<int>>& matrix,
            std::vector<std::vector<int>>& cache) {
        if (cache[i][j]) return cache[i][j];

        int dirs[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        int best = 1;

        for (auto& d : dirs) {
            int ni = i + d[0], nj = j + d[1];

            if (ni >= 0 && nj >= 0 && ni < (int)matrix.size() && nj < (int)matrix[0].size()
                    && matrix[ni][nj] > matrix[i][j]) {
                best = std::max(best, 1 + dfs(ni, nj, matrix, cache));
            }
        }

        return cache[i][j] = best;
    }

public:
    /**
     * @param matrix grid
     * @return       longest increasing path
     */
    int longestIncreasingPath(std::vector<std::vector<int>>& matrix) {
        int m = matrix.size(), n = matrix[0].size();
        std::vector<std::vector<int>> cache(m, std::vector<int>(n, 0));
        int best = 0;

        for (int i = 0; i < m; i++)
            for (int j = 0; j < n; j++)
                best = std::max(best, dfs(i, j, matrix, cache));
        return best;
    }
};

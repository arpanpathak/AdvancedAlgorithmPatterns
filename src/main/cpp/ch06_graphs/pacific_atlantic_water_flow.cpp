#include <queue>
#include <vector>

class PacificAtlanticWaterFlow {
    int dirs[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    std::vector<std::vector<bool>> bfs(std::vector<std::vector<int>>& h,
                                       std::queue<std::pair<int, int>>& starts) {
        int m = h.size(), n = h[0].size();
        std::vector<std::vector<bool>> reach(m, std::vector<bool>(n, false));

        while (!starts.empty()) {
            auto [r, c] = starts.front(); starts.pop();
            reach[r][c] = true;

            for (auto& d : dirs) {
                int nr = r + d[0], nc = c + d[1];
                if (nr >= 0 && nr < m && nc >= 0 && nc < n &&
                    !reach[nr][nc] && h[nr][nc] >= h[r][c]) {
                    starts.push({nr, nc});
                }
            }
        }

        return reach;
    }

public:
    /**
     * @param heights elevation grid
     * @return        cells draining to both oceans
     */
    std::vector<std::vector<int>> pacificAtlantic(std::vector<std::vector<int>>& heights) {
        int m = heights.size(), n = heights[0].size();

        std::queue<std::pair<int, int>> ps, as;

        for (int i = 0; i < m; i++) { ps.push({i, 0}); as.push({i, n - 1}); }
        for (int j = 0; j < n; j++) { ps.push({0, j}); as.push({m - 1, j}); }

        auto pacific = bfs(heights, ps);
        auto atlantic = bfs(heights, as);

        std::vector<std::vector<int>> result;

        for (int i = 0; i < m; i++)
            for (int j = 0; j < n; j++)
                if (pacific[i][j] && atlantic[i][j]) result.push_back({i, j});
        return result;
    }
};

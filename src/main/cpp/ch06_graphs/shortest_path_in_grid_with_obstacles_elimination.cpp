#include <vector>
#include <queue>
#include <cstring>

class ShortestPathInGridWithObstaclesElimination {
    struct State { int r, c, steps, k; };

public:
    /**
     * @param grid 0/1 grid
     * @param k    max obstacle eliminations
     * @return     shortest path length or -1
     */
    int shortestPath(std::vector<std::vector<int>>& grid, int k) {
        int rows = grid.size(), cols = grid[0].size();
        int dirs[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        std::vector<std::vector<int>> visited(rows, std::vector<int>(cols, -1));

        std::queue<State> q;
        q.push({0, 0, 0, k});
        visited[0][0] = k;

        while (!q.empty()) {
            auto s = q.front(); q.pop();

            if (s.r == rows - 1 && s.c == cols - 1) return s.steps;

            for (auto& d : dirs) {
                int nr = s.r + d[0], nc = s.c + d[1];
                if (nr < 0 || nc < 0 || nr >= rows || nc >= cols) continue;

                int nk = s.k - grid[nr][nc];
                if (nk >= 0 && nk > visited[nr][nc]) {
                    visited[nr][nc] = nk;
                    q.push({nr, nc, s.steps + 1, nk});
                }
            }
        }

        return -1;
    }
};

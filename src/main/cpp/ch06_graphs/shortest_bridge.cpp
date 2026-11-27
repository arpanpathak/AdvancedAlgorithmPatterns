#include <vector>
#include <queue>

class ShortestBridge {
    int dirs[4][2] = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};
    std::queue<std::pair<int, int>> queue;

    void dfs(std::vector<std::vector<int>>& grid, int x, int y) {
        int n = grid.size();
        if (x < 0 || y < 0 || x >= n || y >= n || grid[x][y] != 1) return;

        grid[x][y] = 2;
        queue.push({x, y});

        for (auto& d : dirs) dfs(grid, x + d[0], y + d[1]);
    }

public:
    /**
     * @param grid 0/1 grid with two islands
     * @return     min water cells to flip
     */
    int shortestBridge(std::vector<std::vector<int>>& grid) {
        int n = grid.size();

        bool found = false;

        for (int i = 0; i < n && !found; i++)
            for (int j = 0; j < n && !found; j++)
                if (grid[i][j] == 1) { dfs(grid, i, j); found = true; }

        int distance = 0;

        while (!queue.empty()) {
            int size = queue.size();

            for (int s = 0; s < size; s++) {
                auto [x, y] = queue.front(); queue.pop();

                for (auto& d : dirs) {
                    int nx = x + d[0], ny = y + d[1];
                    if (nx < 0 || ny < 0 || nx >= n || ny >= n) continue;

                    if (grid[nx][ny] == 1) return distance;
                    if (grid[nx][ny] == 0) {
                        grid[nx][ny] = 2;
                        queue.push({nx, ny});
                    }
                }
            }
            distance++;
        }

        return -1;
    }
};

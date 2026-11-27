#include <array>
#include <queue>
#include <tuple>
#include <vector>

class ShortestPathInBinaryMatrix {
public:
    int shortestPathBinaryMatrix(std::vector<std::vector<int>>& grid) {
        int n = static_cast<int>(grid.size());
        int m = static_cast<int>(grid[0].size());

        if (grid[0][0] == 1 || grid[n - 1][m - 1] == 1) {
            return -1;
        }

        constexpr std::array<std::pair<int, int>, 8> directions = {{
            {-1, 0}, {1, 0}, {0, -1}, {0, 1},
            {-1, -1}, {-1, 1}, {1, -1}, {1, 1}
        }};

        std::queue<std::tuple<int, int, int>> q;
        grid[0][0] = 2;
        q.emplace(0, 0, 1);

        while (!q.empty()) {
            auto [row, col, dist] = q.front();
            q.pop();

            if (row == n - 1 && col == m - 1) {
                return dist;
            }

            for (auto [dr, dc] : directions) {
                int nr = row + dr;
                int nc = col + dc;
                if (nr < 0 || nr >= n || nc < 0 || nc >= m || grid[nr][nc] != 0) {
                    continue;
                }

                grid[nr][nc] = 2;
                q.emplace(nr, nc, dist + 1);
            }
        }

        return -1;
    }
};

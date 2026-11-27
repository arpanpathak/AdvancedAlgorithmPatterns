#include <algorithm>
#include <array>
#include <queue>
#include <utility>
#include <vector>

class MaximumNumberOfFishInAGrid {
public:
    int findMaxFish(std::vector<std::vector<int>>& grid) {
        int rows = static_cast<int>(grid.size());
        int cols = static_cast<int>(grid[0].size());
        int maxFish = 0;

        constexpr std::array<std::pair<int, int>, 4> directions = {{
            {1, 0}, {0, 1}, {-1, 0}, {0, -1}
        }};

        auto bfs = [&](int startRow, int startCol) -> int {
            std::queue<std::pair<int, int>> q;
            int total = grid[startRow][startCol];
            grid[startRow][startCol] = 0;
            q.emplace(startRow, startCol);

            while (!q.empty()) {
                auto [r, c] = q.front();
                q.pop();

                for (auto [dr, dc] : directions) {
                    int nr = r + dr;
                    int nc = c + dc;
                    if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && grid[nr][nc] > 0) {
                        total += grid[nr][nc];
                        grid[nr][nc] = 0;
                        q.emplace(nr, nc);
                    }
                }
            }

            return total;
        };

        for (int r = 0; r < rows; ++r) {
            for (int c = 0; c < cols; ++c) {
                if (grid[r][c] > 0) {
                    maxFish = std::max(maxFish, bfs(r, c));
                }
            }
        }

        return maxFish;
    }
};

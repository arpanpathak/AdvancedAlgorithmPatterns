#include <algorithm>
#include <array>
#include <vector>

class PathWithMaximumGold {
public:
    int getMaximumGold(std::vector<std::vector<int>>& grid) {
        int maxGold = 0;
        int rows = static_cast<int>(grid.size());
        int cols = static_cast<int>(grid[0].size());

        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                if (grid[r][c] > 0) {
                    maxGold = std::max(maxGold, dfs(grid, r, c));
                }
            }
        }

        return maxGold;
    }

private:
    static constexpr std::array<std::pair<int, int>, 4> kDirs = {
        {{0, 1}, {0, -1}, {1, 0}, {-1, 0}}
    };

    int dfs(std::vector<std::vector<int>>& grid, int r, int c) {
        int rows = static_cast<int>(grid.size());
        int cols = static_cast<int>(grid[0].size());
        if (r < 0 || r >= rows || c < 0 || c >= cols || grid[r][c] == 0) {
            return 0;
        }

        int gold = grid[r][c];
        grid[r][c] = 0;

        int maxSubPath = 0;

        for (const auto& [dr, dc] : kDirs) {
            maxSubPath = std::max(maxSubPath, dfs(grid, r + dr, c + dc));
        }

        grid[r][c] = gold;
        return gold + maxSubPath;
    }
};

#include <vector>
#include <algorithm>

class MaxAreaOfIsland {
    int rows, cols;

    int dfs(std::vector<std::vector<int>>& grid, int r, int c) {
        if (r < 0 || c < 0 || r >= rows || c >= cols || grid[r][c] == 0) return 0;

        grid[r][c] = 0;                       // sink: visited
        return 1 + dfs(grid, r + 1, c) + dfs(grid, r - 1, c)
                 + dfs(grid, r, c + 1) + dfs(grid, r, c - 1);
    }

public:
    /**
     * @param grid 0/1 grid
     * @return     max island area
     */
    int maxAreaOfIsland(std::vector<std::vector<int>>& grid) {
        rows = grid.size();
        cols = grid[0].size();
        int best = 0;

        for (int r = 0; r < rows; r++)
            for (int c = 0; c < cols; c++)
                if (grid[r][c] == 1) best = std::max(best, dfs(grid, r, c));

        return best;
    }
};

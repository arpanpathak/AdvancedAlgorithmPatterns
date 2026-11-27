#include <vector>
#include <algorithm>
#include <cstring>

class CherryPickup {
    int n;
    std::vector<std::vector<int>> grid;
    int memo[50][50][50];

    int dfs(int row, int c1, int c2) {
        int row2 = row + c1 - c2;
        if (row >= n || c1 >= n || row2 >= n || c2 >= n) return INT_MIN;
        if (grid[row][c1] == -1 || grid[row2][c2] == -1) return INT_MIN;

        if (memo[row][c1][c2] != -1) return memo[row][c1][c2];
        if (row == n - 1 && c1 == n - 1 && c2 == n - 1) return grid[n - 1][n - 1];

        int cherries = grid[row][c1] + (c1 == c2 ? 0 : grid[row2][c2]);
        cherries += std::max({dfs(row + 1, c1, c2), dfs(row + 1, c1, c2 + 1),
                              dfs(row + 1, c1 + 1, c2), dfs(row + 1, c1 + 1, c2 + 1)});
        return memo[row][c1][c2] = cherries;
    }

public:
    /**
     * @param grid cherry grid (1 cherry, 0 empty, -1 blocked)
     * @return     max cherries collected on the round trip
     */
    int cherryPickup(std::vector<std::vector<int>>& grid) {
        this->grid = grid;
        n = grid.size();
        std::memset(memo, -1, sizeof memo);
        return std::max(0, dfs(0, 0, 0));
    }
};

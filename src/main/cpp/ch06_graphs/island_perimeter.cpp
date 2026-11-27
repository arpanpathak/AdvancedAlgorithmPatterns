#include <vector>

class IslandPerimeter {
public:
    /**
     * @param grid 0/1 grid
     * @return     island perimeter
     */
    int islandPerimeter(std::vector<std::vector<int>>& grid) {
        int perimeter = 0;
        int m = grid.size(), n = grid[0].size();

        for (int r = 0; r < m; r++) {
            for (int c = 0; c < n; c++) {
                if (grid[r][c] == 1) {
                    if (r == 0 || grid[r - 1][c] == 0) perimeter++;
                    if (r == m - 1 || grid[r + 1][c] == 0) perimeter++;
                    if (c == 0 || grid[r][c - 1] == 0) perimeter++;
                    if (c == n - 1 || grid[r][c + 1] == 0) perimeter++;
                }
            }
        }

        return perimeter;
    }
};

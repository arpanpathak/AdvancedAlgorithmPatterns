#include <vector>
#include <map>

class EqualRowAndColumnPairs {
public:
    /**
     * @param grid n x n grid
     * @return     count of equal row/column pairs
     */
    int equalPairs(std::vector<std::vector<int>>& grid) {
        int n = grid.size();
        std::map<std::vector<int>, int> rows;

        for (auto& row : grid) rows[row]++;

        int count = 0;

        for (int c = 0; c < n; c++) {
            std::vector<int> col;

            for (int r = 0; r < n; r++) col.push_back(grid[r][c]);
            count += rows[col];
        }

        return count;
    }
};

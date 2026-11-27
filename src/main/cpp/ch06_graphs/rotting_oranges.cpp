#include <queue>
#include <vector>

class RottingOranges {
public:
    /**
     * @param grid 0=empty, 1=fresh, 2=rotten
     * @return     minutes until no fresh orange, or -1
     */
    int orangesRotting(std::vector<std::vector<int>>& grid) {
        int rows = grid.size(), cols = grid[0].size();
        std::vector<std::pair<int,int>> dirs = {{0,1},{1,0},{0,-1},{-1,0}};
        std::queue<std::pair<int,int>> queue;
        int fresh = 0;

        for (int r = 0; r < rows; r++)               // seed sources, count fresh
            for (int c = 0; c < cols; c++) {
                if (grid[r][c] == 2) queue.push({r, c});
                else if (grid[r][c] == 1) fresh++;
            }

        if (fresh == 0) return 0;

        int minutes = 0;

        while (!queue.empty()) {
            int size = queue.size();                 // one minute = one full level

            for (int k = 0; k < size; k++) {
                auto [r, c] = queue.front(); queue.pop();

                for (auto& [dr, dc] : dirs) {
                    int nr = r + dr, nc = c + dc;
                    if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && grid[nr][nc] == 1) {
                        grid[nr][nc] = 2;            // rot it
                        fresh--;
                        queue.push({nr, nc});
                    }
                }
            }
            minutes++;
        }

        return fresh == 0 ? minutes - 1 : -1;
    }
};

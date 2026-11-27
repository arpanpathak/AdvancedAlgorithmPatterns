#include <vector>
#include <unordered_map>
#include <unordered_set>
#include <algorithm>

class MakingALargeIsland {
    int n;
    std::vector<std::vector<int>> grid;
    std::unordered_map<int, int> sizes;
    int dirs[4][2] = {{0, 1}, {0, -1}, {1, 0}, {-1, 0}};

    int dfs(int r, int c, int id) {
        if (r < 0 || c < 0 || r >= n || c >= n || grid[r][c] != 1) return 0;
        grid[r][c] = id;

        int size = 1;

        for (auto& d : dirs) size += dfs(r + d[0], c + d[1], id);
        return size;
    }

public:
    /**
     * @param grid 0/1 grid (mutated with island IDs)
     * @return     max island area after flipping one 0
     */
    int largestIsland(std::vector<std::vector<int>>& grid) {
        this->grid = grid;
        n = grid.size();
        int max = 0, id = 2;

        for (int r = 0; r < n; r++)
            for (int c = 0; c < n; c++)
                if (grid[r][c] == 1) {
                    int size = dfs(r, c, id);
                    sizes[id++] = size;
                    max = std::max(max, size);
                }

        for (int r = 0; r < n; r++)
            for (int c = 0; c < n; c++)
                if (grid[r][c] == 0) {
                    std::unordered_set<int> seen;
                    int candidate = 1;

                    for (auto& d : dirs) {
                        int nr = r + d[0], nc = c + d[1];
                        if (nr >= 0 && nr < n && nc >= 0 && nc < n && grid[nr][nc] > 1
                                && seen.insert(grid[nr][nc]).second) {
                            candidate += sizes[grid[nr][nc]];
                        }
                    }
                    max = std::max(max, candidate);
                }
        return max;
    }
};

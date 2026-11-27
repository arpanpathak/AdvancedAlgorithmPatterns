#include <vector>
#include <queue>
#include <climits>

class ShortestDistanceFromAllBuildings {
    int dirs[4][2] = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};

public:
    /**
     * @param grid 0/1/2 grid
     * @return      min total distance or -1
     */
    int shortestDistance(std::vector<std::vector<int>>& grid) {
        int rows = grid.size(), cols = grid[0].size();
        std::vector<std::vector<int>> total(rows, std::vector<int>(cols, 0));
        int marker = 0, buildings = 0;

        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                if (grid[r][c] == 1) {
                    buildings++;
                    std::queue<std::pair<int, int>> q;
                    q.push({r, c});
                    int dist = 1;

                    while (!q.empty()) {
                        int size = q.size();

                        while (size--) {
                            auto [cr, cc] = q.front(); q.pop();

                            for (auto& d : dirs) {
                                int nr = cr + d[0], nc = cc + d[1];

                                if (nr >= 0 && nc >= 0 && nr < rows && nc < cols
                                        && grid[nr][nc] == marker) {
                                    grid[nr][nc] = marker - 1;
                                    total[nr][nc] += dist;
                                    q.push({nr, nc});
                                }
                            }
                        }
                        dist++;
                    }
                    marker--;
                }
            }
        }

        int best = INT_MAX;

        for (int r = 0; r < rows; r++)
            for (int c = 0; c < cols; c++)
                if (grid[r][c] == marker) best = std::min(best, total[r][c]);

        return best == INT_MAX ? -1 : best;
    }
};

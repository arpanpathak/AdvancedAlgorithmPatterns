#include <functional>
#include <queue>
#include <vector>

class TrappingRainWaterII {
    struct Cell {
        int height, r, c;
        bool operator>(const Cell& o) const { return height > o.height; }
    };

public:
    /**
     * @param heightMap m x n matrix of ground heights
     * @return          total water volume trapped
     */
    int trapRainWater(std::vector<std::vector<int>>& heightMap) {
        int rows = heightMap.size(), cols = heightMap[0].size();
        std::vector<std::vector<bool>> visited(rows, std::vector<bool>(cols, false));
        std::priority_queue<Cell, std::vector<Cell>, std::greater<Cell>> pq;

        for (int r = 0; r < rows; r++) {                 // seed the boundary
            pq.push({heightMap[r][0], r, 0});
            pq.push({heightMap[r][cols - 1], r, cols - 1});
            visited[r][0] = visited[r][cols - 1] = true;
        }

        for (int c = 1; c < cols - 1; c++) {
            pq.push({heightMap[0][c], 0, c});
            pq.push({heightMap[rows - 1][c], rows - 1, c});
            visited[0][c] = visited[rows - 1][c] = true;
        }

        int water = 0;
        int dr[4] = {0, 1, 0, -1}, dc[4] = {1, 0, -1, 0};

        while (!pq.empty()) {
            auto [h, r, c] = pq.top();                   // the weakest wall now
            pq.pop();

            for (int i = 0; i < 4; i++) {
                int nr = r + dr[i], nc = c + dc[i];
                if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && !visited[nr][nc]) {
                    visited[nr][nc] = true;
                    water += std::max(0, h - heightMap[nr][nc]);
                    pq.push({std::max(h, heightMap[nr][nc]), nr, nc});
                }
            }
        }

        return water;
    }
};

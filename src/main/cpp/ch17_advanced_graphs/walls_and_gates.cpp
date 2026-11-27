#include <queue>
#include <vector>
#include <climits>

class WallsAndGates {
public:
    /**
     * @param rooms grid: -1 wall, 0 gate, INT_MAX empty room (filled in place)
     */
    void wallsAndGates(std::vector<std::vector<int>>& rooms) {
        int m = rooms.size(), n = rooms[0].size();
        std::vector<std::pair<int,int>> dirs = {{0,1},{0,-1},{1,0},{-1,0}};
        std::queue<std::pair<int,int>> queue;

        for (int i = 0; i < m; i++)                          // seed all gates
            for (int j = 0; j < n; j++)
                if (rooms[i][j] == 0) queue.push({i, j});

        while (!queue.empty()) {
            auto [x, y] = queue.front(); queue.pop();

            for (auto& [dx, dy] : dirs) {
                int nx = x + dx, ny = y + dy;
                if (nx >= 0 && nx < m && ny >= 0 && ny < n && rooms[nx][ny] == INT_MAX) {
                    rooms[nx][ny] = rooms[x][y] + 1;        // nearest gate found
                    queue.push({nx, ny});
                }
            }
        }
    }
};

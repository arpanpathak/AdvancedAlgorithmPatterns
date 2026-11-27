#include <queue>
#include <vector>

class SurroundedRegions {
public:
    /**
     * @param board grid of 'X' and 'O' (modified in place)
     */
    void solve(std::vector<std::vector<char>>& board) {
        int m = board.size(), n = board[0].size();
        std::queue<std::pair<int, int>> queue;

        for (int i = 0; i < m; i++) {
            if (board[i][0] == 'O') queue.push({i, 0});
            if (board[i][n - 1] == 'O') queue.push({i, n - 1});
        }

        for (int j = 0; j < n; j++) {
            if (board[0][j] == 'O') queue.push({0, j});
            if (board[m - 1][j] == 'O') queue.push({m - 1, j});
        }

        int dirs[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

        while (!queue.empty()) {
            auto [x, y] = queue.front(); queue.pop();
            board[x][y] = '#';

            for (auto& d : dirs) {
                int nx = x + d[0], ny = y + d[1];
                if (nx >= 0 && nx < m && ny >= 0 && ny < n && board[nx][ny] == 'O') {
                    queue.push({nx, ny});
                }
            }
        }

        for (int i = 0; i < m; i++)
            for (int j = 0; j < n; j++) {
                if (board[i][j] == '#') board[i][j] = 'O';
                else if (board[i][j] == 'O') board[i][j] = 'X';
            }
    }
};

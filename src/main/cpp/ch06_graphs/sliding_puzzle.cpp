#include <string>
#include <queue>
#include <unordered_set>

class SlidingPuzzle {
    int dirs[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

public:
    /**
     * @param board 2x3 puzzle board
     * @return      min moves to "123450", or -1
     */
    int slidingPuzzle(std::vector<std::vector<int>>& board) {
        std::string start;

        for (auto& row : board) for (int v : row) start += std::to_string(v);

        if (start == "123450") return 0;

        std::queue<std::string> queue;
        std::unordered_set<std::string> visited;
        queue.push(start);
        visited.insert(start);
        int moves = 0;

        while (!queue.empty()) {
            int size = queue.size();

            for (int i = 0; i < size; i++) {
                std::string cur = queue.front(); queue.pop();
                if (cur == "123450") return moves;

                int z = cur.find('0');
                int r = z / 3, c = z % 3;

                for (auto& d : dirs) {
                    int nr = r + d[0], nc = c + d[1];
                    if (nr >= 0 && nr < 2 && nc >= 0 && nc < 3) {
                        std::swap(cur[z], cur[nr * 3 + nc]);
                        if (visited.insert(cur).second) queue.push(cur);
                        std::swap(cur[z], cur[nr * 3 + nc]);   // restore
                    }
                }
            }
            moves++;
        }

        return -1;
    }
};

#include <vector>
#include <string>
#include <queue>

class TheMazeIII {
    struct State {
        int dist, x, y;
        std::string path;

        bool operator<(const State& o) const {
            if (dist != o.dist) return dist > o.dist;
            return path > o.path;
        }
    };

public:
    /**
     * @param maze 0/1 maze
     * @param ball start cell
     * @param hole target cell
     * @return     shortest path directions, or "impossible"
     */
    std::string findShortestWay(std::vector<std::vector<int>>& maze,
                                std::vector<int>& ball, std::vector<int>& hole) {
        int m = maze.size(), n = maze[0].size();
        int dirs[4][3] = {{1, 0, 'd'}, {0, -1, 'l'}, {0, 1, 'r'}, {-1, 0, 'u'}};

        std::priority_queue<State> pq;
        std::vector<std::vector<int>> best(m, std::vector<int>(n, INT_MAX));

        pq.push({0, ball[0], ball[1], ""});

        while (!pq.empty()) {
            State state = pq.top(); pq.pop();

            if (state.x == hole[0] && state.y == hole[1]) return state.path;
            if (state.dist > best[state.x][state.y]) continue;

            best[state.x][state.y] = state.dist;

            for (auto& d : dirs) {
                int nx = state.x, ny = state.y, nd = state.dist;

                while (nx + d[0] >= 0 && nx + d[0] < m && ny + d[1] >= 0 && ny + d[1] < n
                        && maze[nx + d[0]][ny + d[1]] == 0) {
                    nx += d[0];
                    ny += d[1];
                    nd++;

                    if (nx == hole[0] && ny == hole[1]) break;
                }

                pq.push({nd, nx, ny, state.path + (char)d[2]});
            }
        }

        return "impossible";
    }
};

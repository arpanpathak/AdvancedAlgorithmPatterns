#include <queue>
#include <vector>

class ShortestPathVisitingAllNodes {
public:
    /**
     * @param graph adjacency list
     * @return      shortest path length visiting every node
     */
    int shortestPathLength(std::vector<std::vector<int>>& graph) {
        int n = graph.size();
        int target = (1 << n) - 1;
        std::vector<std::vector<bool>> visited(n, std::vector<bool>(target + 1, false));
        std::queue<std::vector<int>> q;              // {node, mask, steps}

        for (int i = 0; i < n; i++) {                // every node can start the walk
            q.push({i, 1 << i, 0});
            visited[i][1 << i] = true;
        }

        while (!q.empty()) {
            auto state = q.front(); q.pop();
            int node = state[0], mask = state[1], steps = state[2];
            if (mask == target) return steps;        // visited everything: done

            for (int next : graph[node]) {
                int newMask = mask | (1 << next);
                if (!visited[next][newMask]) {
                    visited[next][newMask] = true;
                    q.push({next, newMask, steps + 1});
                }
            }
        }

        return -1;
    }
};

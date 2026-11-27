#include <algorithm>
#include <vector>

class CriticalConnectionsInANetwork {
    std::vector<std::vector<int>> graph;
    std::vector<std::vector<int>> result;
    std::vector<int> label, low;
    std::vector<bool> visited;
    int depth = 0;

    void dfs(int node, int parent) {
        visited[node] = true;
        label[node] = low[node] = depth++;

        for (int next : graph[node]) {
            if (next == parent) continue;

            if (!visited[next]) {
                dfs(next, node);

                if (label[node] < low[next]) {             // bridge!
                    result.push_back({node, next});
                }
                low[node] = std::min(low[node], low[next]);
            } else {
                low[node] = std::min(low[node], label[next]);   // back edge
            }
        }
    }

public:
    /**
     * @param n           number of servers
     * @param connections undirected edges
     * @return            all bridges (critical connections)
     */
    std::vector<std::vector<int>> criticalConnections(int n,
                                                      std::vector<std::vector<int>>& connections) {
        graph.assign(n, {});

        for (auto& e : connections) {
            graph[e[0]].push_back(e[1]);
            graph[e[1]].push_back(e[0]);
        }
        label.assign(n, 0); low.assign(n, 0);
        visited.assign(n, false);

        dfs(0, -1);
        return result;
    }
};

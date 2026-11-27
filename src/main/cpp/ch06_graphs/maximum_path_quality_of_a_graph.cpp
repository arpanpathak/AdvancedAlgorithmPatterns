#include <vector>
#include <algorithm>

class MaximumPathQualityOfAGraph {
    struct Edge { int node, time; };

    int best = 0;

    void dfs(int node, int time, int quality, std::vector<int>& values,
             std::vector<std::vector<Edge>>& graph, std::vector<bool>& visited, int maxTime) {
        if (time > maxTime) return;
        if (node == 0) best = std::max(best, quality);

        for (auto& e : graph[node]) {
            int nt = time + e.time;
            if (nt > maxTime) continue;

            if (!visited[e.node]) {
                visited[e.node] = true;
                dfs(e.node, nt, quality + values[e.node], values, graph, visited, maxTime);
                visited[e.node] = false;
            } else {
                dfs(e.node, nt, quality, values, graph, visited, maxTime);
            }
        }
    }

public:
    /**
     * @param values  node values
     * @param edges   undirected weighted edges
     * @param maxTime budget
     * @return        max collected quality
     */
    int maximalPathQuality(std::vector<int>& values, std::vector<std::vector<int>>& edges, int maxTime) {
        int n = values.size();
        std::vector<std::vector<Edge>> graph(n);

        for (auto& e : edges) {
            graph[e[0]].push_back({e[1], e[2]});
            graph[e[1]].push_back({e[0], e[2]});
        }

        std::vector<bool> visited(n, false);
        visited[0] = true;
        dfs(0, 0, values[0], values, graph, visited, maxTime);
        return best;
    }
};

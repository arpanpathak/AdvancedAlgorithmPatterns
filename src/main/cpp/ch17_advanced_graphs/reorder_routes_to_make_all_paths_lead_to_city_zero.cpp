#include <vector>

class ReorderRoutesToCityZero {
    std::vector<std::vector<std::vector<int>>> graph;
    int changes = 0;

    void dfs(int city, std::vector<bool>& visited) {
        visited[city] = true;

        for (auto& edge : graph[city]) {
            int neighbor = (edge[0] == city) ? edge[1] : edge[0];
            if (!visited[neighbor]) {
                if (edge[0] == city) changes++;   // edge points away from 0: must flip
                dfs(neighbor, visited);
            }
        }
    }

public:
    /**
     * @param n           number of cities
     * @param connections directed roads [from, to]
     * @return            minimum roads to reverse so every city reaches 0
     */
    int minReorder(int n, std::vector<std::vector<int>>& connections) {
        graph.assign(n, {});

        for (auto& edge : connections) {
            graph[edge[0]].push_back(edge);    // forward endpoint
            graph[edge[1]].push_back(edge);    // backward endpoint
        }
        std::vector<bool> visited(n, false);
        dfs(0, visited);
        return changes;
    }
};

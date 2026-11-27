#include <vector>

class MinimumTimeToCollectAllApples {
    std::vector<std::vector<int>> graph;

    int dfs(int node, int parent, std::vector<bool>& hasApple) {
        int total = 0;

        for (int child : graph[node]) {
            if (child == parent) continue;

            int childTime = dfs(child, node, hasApple);

            if (childTime > 0 || hasApple[child]) total += childTime + 2;
        }

        return total;
    }

public:
    /**
     * @param n        node count
     * @param edges    tree edges
     * @param hasApple apple flags
     * @return         minimum traversal time
     */
    int minTime(int n, std::vector<std::vector<int>>& edges, std::vector<bool>& hasApple) {
        graph.assign(n, {});

        for (auto& e : edges) {
            graph[e[0]].push_back(e[1]);
            graph[e[1]].push_back(e[0]);
        }

        return dfs(0, -1, hasApple);
    }
};

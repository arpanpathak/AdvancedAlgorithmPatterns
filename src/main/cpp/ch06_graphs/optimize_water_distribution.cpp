#include <vector>
#include <queue>

class OptimizeWaterDistribution {
    struct Edge { int node, cost; };
    struct Cmp { bool operator()(const Edge& a, const Edge& b) { return a.cost > b.cost; } };

public:
    /**
     * @param n     house count
     * @param wells well costs
     * @param pipes pipe edges
     * @return      min water cost
     */
    int minCostToSupplyWater(int n, std::vector<int>& wells, std::vector<std::vector<int>>& pipes) {
        std::vector<std::vector<Edge>> graph(n + 1);

        for (int i = 0; i < n; i++) graph[0].push_back({i + 1, wells[i]});
        for (auto& p : pipes) {
            graph[p[0]].push_back({p[1], p[2]});
            graph[p[1]].push_back({p[0], p[2]});
        }

        std::priority_queue<Edge, std::vector<Edge>, Cmp> pq;
        std::vector<bool> visited(n + 1, false);
        pq.push({0, 0});

        int total = 0;

        while (!pq.empty()) {
            auto e = pq.top(); pq.pop();
            if (visited[e.node]) continue;

            visited[e.node] = true;
            total += e.cost;

            for (auto& next : graph[e.node]) {
                if (!visited[next.node]) pq.push(next);
            }
        }

        return total;
    }
};

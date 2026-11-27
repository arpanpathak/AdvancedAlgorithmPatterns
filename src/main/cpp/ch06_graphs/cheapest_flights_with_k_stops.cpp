#include <queue>
#include <unordered_map>
#include <vector>

class CheapestFlightsWithKStops {
public:
    /**
     * @param n       number of cities (0..n-1)
     * @param flights flights[i] = [from, to, price]
     * @param src     departure city
     * @param dst     arrival city
     * @param k       max intermediate stops allowed
     * @return        cheapest price with at most k stops, or -1
     */
    int findCheapestPrice(int n, std::vector<std::vector<int>>& flights, int src, int dst, int k) {
        std::unordered_map<int, std::vector<std::pair<int, int>>> graph;

        for (auto& f : flights) graph[f[0]].push_back({f[1], f[2]});

        std::vector<int> minCost(n, INT_MAX);
        // min-heap ordered by (cost, node, stops)
        auto cmp = [](const std::array<int,3>& a, const std::array<int,3>& b) { return a[0] > b[0]; };
        std::priority_queue<std::array<int,3>, std::vector<std::array<int,3>>, decltype(cmp)> pq(cmp);
        pq.push({0, src, 0});
        minCost[src] = 0;

        while (!pq.empty()) {
            auto [cost, node, stops] = pq.top();
            pq.pop();

            if (stops > k + 1 || cost > minCost[node]) continue;
            minCost[node] = cost;

            if (node == dst) return cost;

            for (auto& [next, price] : graph[node]) {
                pq.push({cost + price, next, stops + 1});
            }
        }

        return -1;
    }
};

#include <functional>
#include <queue>
#include <set>
#include <vector>
#include <cmath>

class MinCostToConnectAllPointsPrims {
public:
    /**
     * @param points points[i] = [x, y]
     * @return       minimum cost to connect all points
     */
    int minCostConnectPoints(std::vector<std::vector<int>>& points) {
        std::set<int> remaining;

        for (int i = 0; i < (int)points.size(); i++) remaining.insert(i);

        auto dist = [&](int a, int b) {
            return std::abs(points[a][0] - points[b][0]) + std::abs(points[a][1] - points[b][1]);
        };

        std::priority_queue<std::pair<int, int>,
                            std::vector<std::pair<int, int>>,
                            std::greater<>> pq;          // {weight, dest}
        pq.push({0, 0});                                 // seed: start the tree at point 0
        int total = 0;

        while (!remaining.empty()) {
            auto [weight, dest] = pq.top(); pq.pop();
            if (!remaining.erase(dest)) continue;        // stale entry

            total += weight;                             // cheapest crossing edge: take it

            for (int other : remaining) {
                pq.push({dist(dest, other), other});     // extend the frontier
            }
        }

        return total;
    }
};

#include <algorithm>
#include <numeric>
#include <vector>

class MinCostToConnectAllPoints {
    std::vector<int> parent, rank;

    int find(int x) {
        if (parent[x] != x) parent[x] = find(parent[x]);   // path compression
        return parent[x];
    }

    bool unite(int x, int y) {
        int rx = find(x), ry = find(y);
        if (rx == ry) return false;
        if (rank[rx] < rank[ry]) parent[rx] = ry;          // union by rank
        else if (rank[rx] > rank[ry]) parent[ry] = rx;
        else { parent[ry] = rx; rank[rx]++; }
        return true;
    }

public:
    /**
     * @param points points[i] = [x, y] coordinates
     * @return       minimum total Manhattan distance to connect all points
     */
    int minCostConnectPoints(std::vector<std::vector<int>>& points) {
        int n = points.size();
        std::vector<std::array<int,3>> edges;              // {weight, i, j}

        for (int i = 0; i < n; i++)
            for (int j = i + 1; j < n; j++) {
                int w = std::abs(points[i][0] - points[j][0]) + std::abs(points[i][1] - points[j][1]);
                edges.push_back({w, i, j});
            }
        std::sort(edges.begin(), edges.end());

        parent.resize(n);
        rank.assign(n, 0);
        std::iota(parent.begin(), parent.end(), 0);

        int cost = 0, taken = 0;

        for (auto& [w, i, j] : edges) {
            if (unite(i, j)) {
                cost += w;
                if (++taken == n - 1) break;
            }
        }

        return cost;
    }
};

#include <algorithm>
#include <vector>

class TheEarliestMomentEveryoneBecameFriends {
    struct DSU {
        std::vector<int> parent, rank;
        int components;
        DSU(int n) : parent(n), rank(n, 0), components(n) {
            for (int i = 0; i < n; i++) parent[i] = i;
        }
        int find(int x) {
            if (parent[x] != x) parent[x] = find(parent[x]);   // path compression
            return parent[x];
        }
        void unite(int x, int y) {
            int rx = find(x), ry = find(y);
            if (rx == ry) return;
            if (rank[rx] > rank[ry]) parent[ry] = rx;
            else if (rank[rx] < rank[ry]) parent[rx] = ry;
            else { parent[ry] = rx; rank[rx]++; }
            components--;
        }
    };

public:
    /**
     * @param logs [timestamp, x, y] friendship events
     * @param n    number of people
     * @return     earliest time everyone is connected, or -1
     */
    int earliestAcq(std::vector<std::vector<int>>& logs, int n) {
        std::sort(logs.begin(), logs.end());                   // time order
        DSU ds(n);

        for (auto& log : logs) {
            ds.unite(log[1], log[2]);
            if (ds.components == 1) return log[0];             // everyone connected
        }

        return -1;
    }
};

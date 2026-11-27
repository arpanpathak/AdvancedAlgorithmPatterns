#include <vector>

class FindRedundantConnection {
    std::vector<int> parent;

    int find(int x) {
        if (parent[x] != x) parent[x] = find(parent[x]);   // path compression
        return parent[x];
    }

    bool union_(int x, int y) {
        int rx = find(x), ry = find(y);
        if (rx == ry) return false;              // already connected: cycle
        parent[ry] = rx;
        return true;
    }

public:
    /**
     * @param edges tree + one extra edge
     * @return      the redundant edge
     */
    std::vector<int> findRedundantConnection(std::vector<std::vector<int>>& edges) {
        parent.resize(1001);

        for (int i = 0; i < 1001; i++) parent[i] = i;

        for (auto& e : edges) {
            if (!union_(e[0], e[1])) return e;  // the redundant edge
        }

        return {};
    }
};

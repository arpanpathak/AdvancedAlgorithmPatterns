#include <vector>
#include <set>

class FindArticulationPoints {
    std::vector<std::vector<int>> g;
    std::vector<int> label, low;
    int time = 0;

    void dfs(int u, int parent, std::set<int>& cuts) {
        label[u] = low[u] = time++;
        int children = 0;

        for (int v : g[u]) {
            if (v == parent) continue;

            if (label[v] == -1) {
                children++;
                dfs(v, u, cuts);
                low[u] = std::min(low[u], low[v]);

                if (parent == -1 && children >= 2) cuts.insert(u);
                if (parent != -1 && low[v] >= label[u]) cuts.insert(u);
            } else {
                low[u] = std::min(low[u], label[v]);
            }
        }
    }

public:
    /**
     * @param n           vertex count
     * @param connections undirected edges
     * @return            articulation points
     */
    std::set<int> findCutVertices(int n, std::vector<std::vector<int>>& connections) {
        g.assign(n, {});
        label.assign(n, -1);
        low.assign(n, 0);

        for (auto& e : connections) {
            g[e[0]].push_back(e[1]);
            g[e[1]].push_back(e[0]);
        }

        std::set<int> cuts;

        for (int i = 0; i < n; i++) if (label[i] == -1) dfs(i, -1, cuts);
        return cuts;
    }
};

#include <functional>
#include <vector>

class Kosaraju {
public:
    /**
     * @param n     number of vertices (0..n-1)
     * @param edges directed edges [from, to]
     * @return      the strongly connected components
     */
    std::vector<std::vector<int>> scc(int n, std::vector<std::pair<int,int>>& edges) {
        std::vector<std::vector<int>> adj(n), revAdj(n);

        for (auto& [u, v] : edges) {
            adj[u].push_back(v);
            revAdj[v].push_back(u);                  // transpose, built up front
        }

        std::vector<int> finishOrder;
        std::vector<bool> visited(n, false);

        std::function<void(int)> fillOrder = [&](int v) {
            visited[v] = true;

            for (int nxt : adj[v]) if (!visited[nxt]) fillOrder(nxt);
            finishOrder.push_back(v);                // finished -> record
        };

        for (int i = 0; i < n; i++) if (!visited[i]) fillOrder(i);

        std::fill(visited.begin(), visited.end(), false);
        std::vector<std::vector<int>> components;
        std::vector<int> comp;

        std::function<void(int)> dfsTransposed = [&](int v) {
            visited[v] = true;
            comp.push_back(v);

            for (int nxt : revAdj[v]) if (!visited[nxt]) dfsTransposed(nxt);
        };

        for (int i = (int)finishOrder.size() - 1; i >= 0; i--) {   // last finished first
            comp.clear();
            if (!visited[finishOrder[i]]) {
                dfsTransposed(finishOrder[i]);
                components.push_back(comp);
            }
        }

        return components;
    }
};

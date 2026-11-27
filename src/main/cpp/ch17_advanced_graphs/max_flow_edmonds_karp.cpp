#include <climits>
#include <queue>
#include <vector>

class MaxFlowEdmondsKarp {
public:
    /**
     * @param graph  capacity matrix (directed)
     * @param source source node
     * @param sink   sink node
     * @return       maximum flow
     */
    int maxFlow(std::vector<std::vector<int>>& graph, int source, int sink) {
        int n = graph.size();
        std::vector<std::vector<int>> residual = graph;
        std::vector<int> parent(n);
        int flow = 0;

        while (true) {
            std::fill(parent.begin(), parent.end(), -1);
            parent[source] = source;
            std::queue<int> q;
            q.push(source);

            while (!q.empty() && parent[sink] == -1) {
                int u = q.front(); q.pop();

                for (int v = 0; v < n; v++) {
                    if (parent[v] == -1 && residual[u][v] > 0) {
                        parent[v] = u;
                        q.push(v);
                    }
                }
            }
            if (parent[sink] == -1) break;               // no augmenting path

            int bottleneck = INT_MAX;                    // min capacity along the path

            for (int v = sink; v != source; v = parent[v])
                bottleneck = std::min(bottleneck, residual[parent[v]][v]);

            for (int v = sink; v != source; v = parent[v]) {
                residual[parent[v]][v] -= bottleneck;    // forward: consume
                residual[v][parent[v]] += bottleneck;    // reverse: undo capacity
            }
            flow += bottleneck;
        }

        return flow;
    }
};

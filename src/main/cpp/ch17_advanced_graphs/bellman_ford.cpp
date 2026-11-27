#include <climits>
#include <vector>

class BellmanFord {
    struct Edge { int from, to, weight; };

public:
    /**
     * @param vertices node count
     * @param edges    weighted edges (negative allowed)
     * @param source   start node
     * @return         (distances, hasNegativeCycle)
     */
    std::pair<std::vector<int>, bool> bellmanFord(int vertices,
                                                  std::vector<Edge>& edges, int source) {
        std::vector<int> dist(vertices, INT_MAX);
        dist[source] = 0;

        for (int pass = 0; pass < vertices - 1; pass++) {       // V-1 relaxations
            for (auto& e : edges) {
                if (dist[e.from] != INT_MAX && dist[e.from] + e.weight < dist[e.to]) {
                    dist[e.to] = dist[e.from] + e.weight;
                }
            }
        }

        bool negativeCycle = false;                              // V-th pass

        for (auto& e : edges) {
            if (dist[e.from] != INT_MAX && dist[e.from] + e.weight < dist[e.to]) {
                negativeCycle = true;
                break;
            }
        }

        return {dist, negativeCycle};
    }
};

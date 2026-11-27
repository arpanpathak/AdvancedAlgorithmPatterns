#include <vector>
#include <algorithm>

class FloydWarshall {
public:
    /**
     * @param graph weighted adjacency matrix
     * @return      all-pairs shortest distances
     */
    std::vector<std::vector<int>> floydWarshall(std::vector<std::vector<int>>& graph) {
        int n = graph.size();
        const int INF = 1e9;
        auto dist = graph;

        for (int k = 0; k < n; k++)
            for (int i = 0; i < n; i++)
                for (int j = 0; j < n; j++)
                    if (dist[i][k] < INF && dist[k][j] < INF)
                        dist[i][j] = std::min(dist[i][j], dist[i][k] + dist[k][j]);
        return dist;
    }
};

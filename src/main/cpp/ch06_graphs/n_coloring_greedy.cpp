#include <vector>

class NColoringGreedy {
public:
    /**
     * @param n     vertex count
     * @param paths undirected edges (1-based)
     * @return      a valid 4-coloring
     */
    std::vector<int> gardenNoAdj(int n, std::vector<std::vector<int>>& paths) {
        std::vector<std::vector<int>> graph(n);

        for (auto& p : paths) {
            graph[p[0] - 1].push_back(p[1] - 1);
            graph[p[1] - 1].push_back(p[0] - 1);
        }

        std::vector<int> colors(n, 0);

        for (int i = 0; i < n; i++) {
            bool used[5] = {false};

            for (int nb : graph[i]) if (colors[nb]) used[colors[nb]] = true;

            for (int c = 1; c <= 4; c++) {
                if (!used[c]) { colors[i] = c; break; }
            }
        }

        return colors;
    }
};

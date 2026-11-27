#include <queue>
#include <vector>

class IsGraphBipartite {
public:
    /**
     * @param graph adjacency list of an undirected graph
     * @return      true iff the graph can be split into two independent sets
     */
    bool isBipartite(std::vector<std::vector<int>>& graph) {
        std::vector<int> color(graph.size(), 0);        // 0 = unseen, 1/-1 = sides

        for (int i = 0; i < (int)graph.size(); i++) {
            if (color[i] != 0) continue;                // component already colored
            color[i] = 1;

            std::queue<int> q;
            q.push(i);

            while (!q.empty()) {
                int cur = q.front();
                q.pop();

                for (int n : graph[cur]) {
                    if (color[n] == color[cur]) return false;   // CONFLICT
                    if (color[n] == 0) {
                        color[n] = -color[cur];                 // paint the other side
                        q.push(n);
                    }
                }
            }
        }

        return true;
    }
};

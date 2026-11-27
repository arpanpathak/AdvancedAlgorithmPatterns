#include <vector>
#include <unordered_map>
#include <algorithm>

class FindLengthOfLongestCycle {
    std::vector<int> color;                  // 0, 1, 2
    std::unordered_map<int, int> dist;
    int best = -1;

    void dfs(int node, int d, std::vector<int>& edges) {
        if (color[node] == 2) return;

        if (color[node] == 1) {
            best = std::max(best, d - dist[node]);
            return;
        }

        color[node] = 1;
        dist[node] = d;
        if (edges[node] != -1) dfs(edges[node], d + 1, edges);
        color[node] = 2;
    }

public:
    /**
     * @param edges functional graph edges
     * @return      longest cycle length, or -1
     */
    int longestCycle(std::vector<int>& edges) {
        color.assign(edges.size(), 0);
        best = -1;

        for (int i = 0; i < (int)edges.size(); i++) if (color[i] == 0) dfs(i, 0, edges);
        return best;
    }
};

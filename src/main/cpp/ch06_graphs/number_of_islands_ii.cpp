#include <vector>

class NumberOfIslandsII {
    int find(std::vector<int>& parent, int i) {
        if (parent[i] != i) parent[i] = find(parent, parent[i]);
        return parent[i];
    }

public:
    /**
     * @param m         rows
     * @param n         cols
     * @param positions placements in order
     * @return          island count after each placement
     */
    std::vector<int> numIslands2(int m, int n, std::vector<std::vector<int>>& positions) {
        std::vector<int> parent(m * n, -1);
        std::vector<int> result;
        int dirs[4][2] = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};
        int count = 0;

        for (auto& p : positions) {
            int r = p[0], c = p[1];
            int id = r * n + c;
            if (parent[id] != -1) { result.push_back(count); continue; }

            parent[id] = id;
            count++;

            for (auto& d : dirs) {
                int nr = r + d[0], nc = c + d[1];
                if (nr >= 0 && nr < m && nc >= 0 && nc < n && parent[nr * n + nc] != -1) {
                    int a = find(parent, id), b = find(parent, nr * n + nc);
                    if (a != b) { parent[a] = b; count--; }
                }
            }
            result.push_back(count);
        }

        return result;
    }
};

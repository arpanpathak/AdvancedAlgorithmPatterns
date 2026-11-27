#include <functional>
#include <numeric>
#include <queue>
#include <unordered_map>
#include <vector>

class PowerGridMaintenance {
public:
    std::vector<int> processQueries(
        int c,
        const std::vector<std::vector<int>>& connections,
        const std::vector<std::vector<int>>& queries
    ) {
        std::vector<int> parent(c + 1);
        std::vector<int> rank(c + 1, 0);
        std::iota(parent.begin(), parent.end(), 0);

        auto find = [&](int x) {
            while (parent[x] != x) {
                parent[x] = parent[parent[x]];
                x = parent[x];
            }

            return x;
        };

        auto unite = [&](int a, int b) {
            int ra = find(a);
            int rb = find(b);
            if (ra == rb) {
                return;
            }
            if (rank[ra] < rank[rb]) {
                parent[ra] = rb;
            } else if (rank[ra] > rank[rb]) {
                parent[rb] = ra;
            } else {
                parent[rb] = ra;
                ++rank[ra];
            }
        };

        for (const auto& edge : connections) {
            unite(edge[0], edge[1]);
        }

        using MinHeap = std::priority_queue<int, std::vector<int>, std::greater<int>>;
        std::unordered_map<int, MinHeap> heaps;

        for (int station = 1; station <= c; ++station) {
            heaps[find(station)].push(station);
        }

        std::vector<bool> online(c + 1, true);
        std::vector<int> answers;

        for (const auto& query : queries) {
            int type = query[0];
            int x = query[1];

            if (type == 2) {
                online[x] = false;
                continue;
            }

            if (online[x]) {
                answers.push_back(x);
                continue;
            }

            auto& heap = heaps[find(x)];

            while (!heap.empty() && !online[heap.top()]) {
                heap.pop();
            }
            answers.push_back(heap.empty() ? -1 : heap.top());
        }

        return answers;
    }
};

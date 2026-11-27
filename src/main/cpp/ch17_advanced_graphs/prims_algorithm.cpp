#include <functional>
#include <queue>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>

class PrimsGraph {
    std::unordered_map<int, std::vector<std::pair<int, int>>> graph;

public:
    void addEdge(int source, int dest, int weight) {
        graph[source].emplace_back(dest, weight);
        graph[dest].emplace_back(source, weight);
    }

    int primsAlgorithm(int startVertex) const {
        using HeapEntry = std::pair<int, int>; // (weight, dest)
        std::priority_queue<HeapEntry, std::vector<HeapEntry>, std::greater<HeapEntry>> minHeap;
        std::unordered_set<int> inMst;
        int totalWeight = 0;

        minHeap.emplace(0, startVertex);

        while (!minHeap.empty()) {
            auto [weight, dest] = minHeap.top();
            minHeap.pop();

            if (!inMst.insert(dest).second) {
                continue;
            }

            totalWeight += weight;

            auto it = graph.find(dest);
            if (it == graph.end()) {
                continue;
            }

            for (auto [nextDest, nextWeight] : it->second) {
                if (inMst.find(nextDest) == inMst.end()) {
                    minHeap.emplace(nextWeight, nextDest);
                }
            }
        }

        return inMst.size() == graph.size() ? totalWeight : -1;
    }
};

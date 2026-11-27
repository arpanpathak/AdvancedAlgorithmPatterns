#include <algorithm>
#include <queue>
#include <unordered_map>
#include <vector>

class GraphDiameter {
public:
    int computeGraphDiameter(const std::unordered_map<int, std::vector<int>>& graph) {
        if (graph.empty()) {
            return 0;
        }

        auto bfsEccentricity = [&](int startNode) -> int {
            std::unordered_map<int, int> distances;
            std::queue<int> q;
            distances[startNode] = 0;
            q.push(startNode);

            int maxDist = 0;

            while (!q.empty()) {
                int u = q.front();
                q.pop();
                int distU = distances[u];

                auto it = graph.find(u);
                if (it == graph.end()) {
                    continue;
                }

                for (int v : it->second) {
                    if (distances.find(v) == distances.end()) {
                        int nextDist = distU + 1;
                        distances[v] = nextDist;
                        maxDist = std::max(maxDist, nextDist);
                        q.push(v);
                    }
                }
            }

            return maxDist;
        };

        int diameter = 0;

        for (const auto& [startNode, _] : graph) {
            diameter = std::max(diameter, bfsEccentricity(startNode));
        }

        return diameter;
    }
};

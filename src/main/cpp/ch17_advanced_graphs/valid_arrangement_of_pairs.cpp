#include <unordered_map>
#include <vector>

class ValidArrangementOfPairs {
public:
    std::vector<std::vector<int>> validArrangement(const std::vector<std::vector<int>>& pairs) {
        std::unordered_map<int, std::vector<int>> graph;
        std::unordered_map<int, int> degree;
        graph.reserve(pairs.size());
        degree.reserve(pairs.size());

        for (const auto& pair : pairs) {
            int u = pair[0];
            int v = pair[1];
            graph[u].push_back(v);
            ++degree[u];
            --degree[v];
        }

        int start = pairs[0][0];

        for (const auto& [node, diff] : degree) {
            if (diff == 1) {
                start = node;
                break;
            }
        }

        std::vector<int> stack = {start};
        std::vector<int> itinerary;
        itinerary.reserve(pairs.size() + 1);

        while (!stack.empty()) {
            int current = stack.back();
            auto it = graph.find(current);
            if (it != graph.end() && !it->second.empty()) {
                int next = it->second.back();
                it->second.pop_back();
                stack.push_back(next);
            } else {
                itinerary.push_back(current);
                stack.pop_back();
            }
        }

        std::vector<std::vector<int>> result;
        result.reserve(pairs.size());

        for (int i = static_cast<int>(itinerary.size()) - 2; i >= 0; --i) {
            result.push_back({itinerary[i + 1], itinerary[i]});
        }

        return result;
    }
};

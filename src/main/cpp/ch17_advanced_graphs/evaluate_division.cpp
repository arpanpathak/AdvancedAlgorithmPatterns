#include <queue>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

class EvaluateDivision {
public:
    /**
     * @param equations pairs defining ratios
     * @param values    a / b = values[i]
     * @param queries   x / y to evaluate
     * @return          answers, -1.0 if undeterminable
     */
    std::vector<double> calcEquation(std::vector<std::vector<std::string>>& equations,
                                     std::vector<double>& values,
                                     std::vector<std::vector<std::string>>& queries) {
        std::unordered_map<std::string, std::unordered_map<std::string, double>> graph;

        for (int i = 0; i < (int)equations.size(); i++) {
            auto& u = equations[i][0], & v = equations[i][1];
            graph[u][v] = values[i];
            graph[v][u] = 1.0 / values[i];
        }

        std::vector<double> result;

        for (auto& q : queries) result.push_back(bfs(graph, q[0], q[1]));
        return result;
    }

private:
    double bfs(std::unordered_map<std::string, std::unordered_map<std::string, double>>& graph,
               const std::string& start, const std::string& target) {
        if (!graph.count(start) || !graph.count(target)) return -1.0;
        if (start == target) return 1.0;

        std::queue<std::pair<std::string, double>> q;      // {node, product}
        q.push({start, 1.0});
        std::unordered_set<std::string> visited{start};

        while (!q.empty()) {
            auto [node, product] = q.front(); q.pop();
            if (node == target) return product;

            for (auto& [next, weight] : graph[node]) {
                if (visited.insert(next).second) {
                    q.push({next, product * weight});
                }
            }
        }

        return -1.0;
    }
};

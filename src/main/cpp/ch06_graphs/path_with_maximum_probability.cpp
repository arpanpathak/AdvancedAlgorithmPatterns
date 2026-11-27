#include <vector>
#include <queue>

class PathWithMaximumProbability {
    struct Edge { int to; double p; };
    struct Cmp { bool operator()(const Edge& a, const Edge& b) { return a.p < b.p; } };

public:
    /**
     * @param n          node count
     * @param edges      undirected edges
     * @param succProb   edge probabilities
     * @param start_node start
     * @param end_node   end
     * @return           max path probability
     */
    double maxProbability(int n, std::vector<std::vector<int>>& edges,
                          std::vector<double>& succProb, int start_node, int end_node) {
        std::vector<std::vector<Edge>> graph(n);

        for (int i = 0; i < (int)edges.size(); i++) {
            graph[edges[i][0]].push_back({edges[i][1], succProb[i]});
            graph[edges[i][1]].push_back({edges[i][0], succProb[i]});
        }

        std::vector<double> probs(n, 0.0);
        std::priority_queue<Edge, std::vector<Edge>, Cmp> pq;
        probs[start_node] = 1.0;
        pq.push({start_node, 1.0});

        while (!pq.empty()) {
            auto cur = pq.top(); pq.pop();
            if (cur.to == end_node) return cur.p;

            for (auto& e : graph[cur.to]) {
                double np = cur.p * e.p;
                if (np > probs[e.to]) {
                    probs[e.to] = np;
                    pq.push({e.to, np});
                }
            }
        }

        return 0.0;
    }
};

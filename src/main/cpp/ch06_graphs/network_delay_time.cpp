#include <queue>
#include <vector>
#include <climits>

class NetworkDelayTime {
public:
    /**
     * @param times directed [u, v, weight] edges
     * @param n     node count (1-indexed)
     * @param k     source node
     * @return      time for all nodes to receive the signal, or -1
     */
    int networkDelayTime(std::vector<std::vector<int>>& times, int n, int k) {
        std::vector<std::vector<std::pair<int,int>>> adj(n + 1);

        for (auto& t : times) adj[t[0]].push_back({t[1], t[2]});

        std::vector<int> dist(n + 1, INT_MAX);
        dist[k] = 0;

        auto cmp = [](auto& a, auto& b) { return a.first > b.first; };
        std::priority_queue<std::pair<int,int>, std::vector<std::pair<int,int>>, decltype(cmp)> pq(cmp);
        pq.push({0, k});

        int visited = 0, maxDelay = 0;

        while (!pq.empty()) {
            auto [time, u] = pq.top(); pq.pop();

            if (time > dist[u]) continue;        // stale entry

            visited++;
            maxDelay = std::max(maxDelay, time);

            for (auto& [v, w] : adj[u]) {
                if (dist[u] + w < dist[v]) {     // relaxation
                    dist[v] = dist[u] + w;
                    pq.push({dist[v], v});
                }
            }
        }

        return visited == n ? maxDelay : -1;
    }
};

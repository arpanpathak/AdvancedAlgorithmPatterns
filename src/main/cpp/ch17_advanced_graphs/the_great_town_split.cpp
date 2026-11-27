#include <vector>
#include <cmath>
#include <climits>

class TheGreatTownSplit {
    std::vector<std::vector<int>> children;
    std::vector<long long> population;
    long long total = 0, minDiff = LLONG_MAX;

    long long dfs(int node, int parent) {
        long long sum = population[node];

        for (int child : children[node]) {
            if (child != parent) sum += dfs(child, node);
        }

        if (parent != -1) {
            minDiff = std::min(minDiff, std::llabs(total - 2 * sum));
        }

        return sum;
    }

public:
    /**
     * @param n     region count
     * @param edges tree edges (0-based)
     * @param pops  region populations
     * @return      minimum population difference after one cut
     */
    long long minDifference(int n, std::vector<std::vector<int>>& edges, std::vector<long long>& pops) {
        children.assign(n, {});

        for (auto& e : edges) {
            children[e[0]].push_back(e[1]);
            children[e[1]].push_back(e[0]);
        }

        population = pops;
        total = 0;

        for (long long p : pops) total += p;
        minDiff = LLONG_MAX;

        dfs(0, -1);
        return minDiff;
    }
};

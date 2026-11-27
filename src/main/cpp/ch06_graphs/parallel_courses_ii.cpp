#include <vector>
#include <unordered_map>

class ParallelCoursesII {
    std::unordered_map<int, int> memo;
    int n, k;
    std::vector<int> prereqs;

    int solve(int finished) {
        if (finished == (1 << n) - 1) return 0;
        if (memo.count(finished)) return memo[finished];

        int available = 0;

        for (int i = 0; i < n; i++) {
            if ((finished & (1 << i)) == 0 && (finished & prereqs[i]) == prereqs[i]) {
                available |= (1 << i);
            }
        }

        if (__builtin_popcount(available) <= k) {
            return memo[finished] = 1 + solve(finished | available);
        }

        int best = INT_MAX;

        for (int sub = available; sub > 0; sub = (sub - 1) & available) {
            if (__builtin_popcount(sub) <= k) {
                best = std::min(best, 1 + solve(finished | sub));
            }
        }

        return memo[finished] = best;
    }

public:
    /**
     * @param n            course count
     * @param dependencies prerequisite pairs
     * @param k            semester cap
     * @return             min semesters
     */
    int minNumberOfSemesters(int n, std::vector<std::vector<int>>& dependencies, int k) {
        this->n = n;
        this->k = k;
        prereqs.assign(n, 0);

        for (auto& d : dependencies) {
            prereqs[d[1] - 1] |= (1 << (d[0] - 1));
        }

        return solve(0);
    }
};

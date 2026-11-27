#include <vector>
#include <algorithm>

class MaxProfitAssigningWork {
public:
    /**
     * @param difficulty task difficulties
     * @param profit     task profits
     * @param worker     worker abilities
     * @return           max total profit
     */
    int maxProfitAssignment(std::vector<int>& difficulty, std::vector<int>& profit,
                            std::vector<int>& worker) {
        int n = difficulty.size();
        std::vector<std::pair<int, int>> tasks;

        for (int i = 0; i < n; i++) tasks.push_back({difficulty[i], profit[i]});
        std::sort(tasks.begin(), tasks.end());
        std::sort(worker.begin(), worker.end());

        int idx = 0, best = 0, total = 0;

        for (int ability : worker) {
            while (idx < n && tasks[idx].first <= ability) {
                best = std::max(best, tasks[idx].second);
                idx++;
            }
            total += best;
        }

        return total;
    }
};

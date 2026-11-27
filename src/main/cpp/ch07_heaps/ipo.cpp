#include <algorithm>
#include <functional>
#include <queue>
#include <vector>

class IPO {
public:
    /**
     * @param k       max number of projects
     * @param w       starting capital
     * @param profits profit[i] for project i
     * @param capital capital[i] required by project i
     * @return        maximum capital after at most k projects
     */
    int findMaximizedCapital(int k, int w, std::vector<int>& profits, std::vector<int>& capital) {
        int n = profits.size();
        std::vector<std::pair<int,int>> projects;       // {capital, profit}

        for (int i = 0; i < n; i++) projects.push_back({capital[i], profits[i]});
        std::sort(projects.begin(), projects.end());    // gate: by capital

        std::priority_queue<int> maxHeap;               // ranking: by profit
        int current = w, i = 0;

        while (k-- > 0) {
            while (i < n && projects[i].first <= current) {
                maxHeap.push(projects[i++].second);     // newly affordable -> heap
            }
            if (maxHeap.empty()) break;                 // nothing affordable: stop
            current += maxHeap.top();
            maxHeap.pop();
        }

        return current;
    }
};

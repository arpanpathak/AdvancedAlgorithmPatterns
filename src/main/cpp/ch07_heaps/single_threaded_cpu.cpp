#include <algorithm>
#include <functional>
#include <queue>
#include <vector>

class SingleThreadedCPU {
    struct Task { int enqueueTime, processingTime, index; };

public:
    /**
     * @param tasks tasks[i] = [enqueueTime, processingTime]
     * @return      order of task indices executed
     */
    std::vector<int> getOrder(std::vector<std::vector<int>>& tasks) {
        int n = tasks.size();
        std::vector<Task> all;

        for (int i = 0; i < n; i++) all.push_back({tasks[i][0], tasks[i][1], i});
        std::sort(all.begin(), all.end(),
                  [](const Task& a, const Task& b) { return a.enqueueTime < b.enqueueTime; });

        auto cmp = [](const Task& a, const Task& b) {
            return a.processingTime > b.processingTime ||
                   (a.processingTime == b.processingTime && a.index > b.index);
        };
        std::priority_queue<Task, std::vector<Task>, decltype(cmp)> pq(cmp);

        std::vector<int> result;
        long long time = 0;
        int i = 0;

        while (i < n || !pq.empty()) {
            while (i < n && all[i].enqueueTime <= time) {    // sweep arrivals
                pq.push(all[i++]);
            }

            if (!pq.empty()) {
                Task t = pq.top(); pq.pop();                 // shortest waiting task
                time += t.processingTime;
                result.push_back(t.index);
            } else {
                time = all[i].enqueueTime;                   // idle: jump to next arrival
            }
        }

        return result;
    }
};

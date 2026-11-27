#include <queue>
#include <unordered_map>
#include <unordered_set>
#include <vector>

class BusRoutes {
public:
    /**
     * @param routes bus -> stops
     * @param source start stop
     * @param target target stop
     * @return      fewest buses, or -1
     */
    int numBusesToDestination(std::vector<std::vector<int>>& routes, int source, int target) {
        if (source == target) return 0;

        std::unordered_map<int, std::vector<int>> graph;      // stop -> buses through it

        for (int bus = 0; bus < (int)routes.size(); bus++) {
            for (int stop : routes[bus]) graph[stop].push_back(bus);
        }

        std::queue<std::pair<int, int>> queue;                // {stop, busCount}
        std::unordered_set<int> visitedBuses, visitedStops;
        queue.push({source, 0});
        visitedStops.insert(source);

        while (!queue.empty()) {
            auto [stop, count] = queue.front(); queue.pop();

            if (stop == target) return count;

            for (int bus : graph[stop]) {
                if (visitedBuses.insert(bus).second) {        // first ride of this bus
                    for (int s : routes[bus]) {
                        if (visitedStops.insert(s).second) {
                            queue.push({s, count + 1});
                        }
                    }
                }
            }
        }

        return -1;
    }
};

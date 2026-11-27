#include <functional>
#include <queue>
#include <vector>

class MinimumNumberOfRefuelingStops {
public:
    /**
     * @param target      destination distance
     * @param startFuel   initial fuel
     * @param stations    stations[i] = [position, fuel]
     * @return            minimum refueling stops, or -1 if unreachable
     */
    int minRefuelStops(int target, int startFuel, std::vector<std::vector<int>>& stations) {
        std::priority_queue<int> maxHeap;               // fuels of reachable stations

        int fuel = startFuel, stops = 0, i = 0, n = stations.size();

        while (fuel < target) {
            while (i < n && stations[i][0] <= fuel) {   // reachable stations join the heap
                maxHeap.push(stations[i][1]);
                i++;
            }
            if (maxHeap.empty()) return -1;             // stuck with no saved options

            fuel += maxHeap.top(); maxHeap.pop();       // retroactively take the best station
            stops++;
        }

        return stops;
    }
};

#include <algorithm>
#include <vector>

class CarFleet {
public:
    /**
     * @param target   destination distance
     * @param position position[i] of car i
     * @param speed    speed[i] of car i
     * @return         number of fleets reaching the target
     */
    int carFleet(int target, std::vector<int>& position, std::vector<int>& speed) {
        int n = position.size();
        std::vector<std::pair<int, double>> cars;        // {position, time}

        for (int i = 0; i < n; i++) {
            cars.push_back({position[i], (double)(target - position[i]) / speed[i]});
        }
        std::sort(cars.begin(), cars.end(),              // position descending
                  [](const auto& a, const auto& b) { return a.first > b.first; });

        int fleets = 0;
        double slowest = 0;

        for (auto& [_, eta] : cars) {
            if (eta > slowest) {                         // later than the fleet ahead: new fleet
                fleets++;
                slowest = eta;
            }
        }

        return fleets;
    }
};

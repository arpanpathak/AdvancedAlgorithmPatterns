#include <vector>
#include <algorithm>

class LatestTimeToCatchABus {
public:
    /**
     * @param buses      bus times
     * @param passengers passenger times
     * @param capacity   seats per bus
     * @return           latest catch time
     */
    int latestTimeCatchTheBus(std::vector<int>& buses, std::vector<int>& passengers, int capacity) {
        std::sort(buses.begin(), buses.end());
        std::sort(passengers.begin(), passengers.end());

        int idx = 0, count = 0;

        for (int bus : buses) {
            count = 0;

            while (idx < (int)passengers.size() && count < capacity && passengers[idx] <= bus) {
                idx++;
                count++;
            }
        }

        int latest = count < capacity ? buses.back() : passengers[idx - 1];

        int i = idx - 1;

        while (i >= 0 && passengers[i] == latest) {
            latest--;
            i--;
        }

        return latest;
    }
};

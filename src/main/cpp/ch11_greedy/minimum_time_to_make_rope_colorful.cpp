#include <string>
#include <vector>
#include <algorithm>

class MinimumTimeToMakeRopeColorful {
public:
    /**
     * @param colors      balloon colors
     * @param neededTime  removal times
     * @return            min total removal time
     */
    int minCost(std::string colors, std::vector<int>& neededTime) {
        int total = 0;

        for (int i = 1; i < (int)neededTime.size(); i++) {
            if (colors[i] == colors[i - 1]) {
                total += std::min(neededTime[i], neededTime[i - 1]);
                neededTime[i] = std::max(neededTime[i], neededTime[i - 1]);
            }
        }

        return total;
    }
};

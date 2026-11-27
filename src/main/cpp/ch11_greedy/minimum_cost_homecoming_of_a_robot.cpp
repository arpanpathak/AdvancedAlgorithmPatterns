#include <vector>

class MinimumCostHomecomingOfARobot {
public:
    int minCost(
        const std::vector<int>& startPos,
        const std::vector<int>& homePos,
        const std::vector<int>& rowCosts,
        const std::vector<int>& colCosts
    ) {
        int totalCost = 0;

        int r = startPos[0];

        while (r != homePos[0]) {
            r += (r < homePos[0]) ? 1 : -1;
            totalCost += rowCosts[r];
        }

        int c = startPos[1];

        while (c != homePos[1]) {
            c += (c < homePos[1]) ? 1 : -1;
            totalCost += colCosts[c];
        }

        return totalCost;
    }
};

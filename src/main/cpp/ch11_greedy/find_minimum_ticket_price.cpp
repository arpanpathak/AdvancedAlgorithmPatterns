#include <vector>
#include <algorithm>
#include <climits>

class FindMinimumTicketPrice {
public:
    /**
     * @param departure    departure costs by day
     * @param returnPrices return costs by day
     * @return             minimum total trip cost
     */
    int findMinimumTicketCost(std::vector<int>& departure, std::vector<int>& returnPrices) {
        int minReturn = INT_MAX, minCost = INT_MAX;

        for (int i = returnPrices.size() - 1; i >= 0; i--) {
            minReturn = std::min(minReturn, returnPrices[i]);
            minCost = std::min(minCost, departure[i] + minReturn);
        }

        return minCost;
    }
};

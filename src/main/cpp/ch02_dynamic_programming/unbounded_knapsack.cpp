#include <vector>
#include <algorithm>

class UnboundedKnapsack {
public:
    /**
     * @param weights  the weight of each item
     * @param values   the value of each item
     * @param capacity the total weight the knapsack can carry
     * @return         the maximum total value achievable with total weight <= capacity
     */
    int unboundedKnapsack(const std::vector<int>& weights, const std::vector<int>& values, int capacity) {
        std::vector<int> dp(capacity + 1, 0);

        for (int i = 0; i < (int)weights.size(); i++) {
            for (int c = weights[i]; c <= capacity; c++) {   // ascending = unbounded semantics
                dp[c] = std::max(dp[c], dp[c - weights[i]] + values[i]);
            }
        }

        return dp[capacity];
    }
};

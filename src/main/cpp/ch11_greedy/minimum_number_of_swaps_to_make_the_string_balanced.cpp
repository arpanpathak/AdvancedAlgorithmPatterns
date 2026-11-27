#include <string>
#include <algorithm>

class MinimumNumberOfSwapsToMakeTheStringBalanced {
public:
    /**
     * @param s bracket string
     * @return   min swaps
     */
    int minSwaps(std::string s) {
        int imbalance = 0, maxImbalance = 0;

        for (char c : s) {
            if (c == '[') imbalance--;
            else imbalance++;

            maxImbalance = std::max(maxImbalance, imbalance);
        }

        return (maxImbalance + 1) / 2;
    }
};

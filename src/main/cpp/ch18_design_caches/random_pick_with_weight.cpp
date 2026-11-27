#include <vector>
#include <cstdlib>

class RandomPickWithWeight {
    std::vector<int> prefix;
    int total = 0;

public:
    RandomPickWithWeight(std::vector<int>& w) {
        for (int weight : w) {
            total += weight;
            prefix.push_back(total);
        }
    }

    /**
     * @return an index proportional to its weight
     */
    int pickIndex() {
        int r = rand() % total + 1;

        int left = 0, right = prefix.size() - 1;

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (prefix[mid] < r) left = mid + 1;
            else right = mid;
        }

        return left;
    }
};

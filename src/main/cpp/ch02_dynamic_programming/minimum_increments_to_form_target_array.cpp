#include <algorithm>
#include <vector>

class MinimumNumberOfIncrementsSubarraysFormATargetArray {
public:
    int minNumberOperations(const std::vector<int>& target) {
        int operations = target[0];

        for (std::size_t i = 1; i < target.size(); ++i) {
            operations += std::max(0, target[i] - target[i - 1]);
        }

        return operations;
    }
};

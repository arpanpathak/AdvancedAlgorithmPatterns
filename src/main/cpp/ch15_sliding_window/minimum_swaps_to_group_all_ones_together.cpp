#include <algorithm>
#include <numeric>
#include <vector>

class MinimumSwapsToGroupAllOnesTogether {
public:
    int minSwaps(const std::vector<int>& data) {
        int totalOnes = std::accumulate(data.begin(), data.end(), 0);

        if (totalOnes == 0 || totalOnes == static_cast<int>(data.size())) {
            return 0;
        }

        int currentOnes = 0;

        for (int i = 0; i < totalOnes; i++) {
            currentOnes += data[i];
        }

        int maxOnes = currentOnes;

        for (int i = totalOnes; i < static_cast<int>(data.size()); i++) {
            currentOnes += data[i] - data[i - totalOnes];
            maxOnes = std::max(maxOnes, currentOnes);
        }

        return totalOnes - maxOnes;
    }
};

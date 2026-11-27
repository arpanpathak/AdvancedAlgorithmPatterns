#include <vector>
#include <algorithm>

class MinimumNumberOfTapsToWaterGarden {
public:
    /**
     * @param n      garden length
     * @param ranges tap ranges
     * @return       min taps, or -1
     */
    int minTaps(int n, std::vector<int>& ranges) {
        std::vector<int> maxReach(n + 1);

        for (int i = 0; i <= n; i++) {
            int left = std::max(0, i - ranges[i]);
            int right = std::min(n, i + ranges[i]);
            maxReach[left] = std::max(maxReach[left], right);
        }

        int taps = 0, currEnd = 0, farthest = 0;

        for (int i = 0; i < n; i++) {
            farthest = std::max(farthest, maxReach[i]);

            if (i == currEnd) {
                taps++;
                currEnd = farthest;
                if (currEnd >= n) return taps;
                if (currEnd <= i) return -1;
            }
        }

        return -1;
    }
};

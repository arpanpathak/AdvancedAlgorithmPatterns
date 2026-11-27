#include <algorithm>
#include <vector>

class MinimumNumberOfArrowsToBurstBalloons {
public:
    /**
     * @param points balloon spans [x_start, x_end]
     * @return       minimum arrows to burst all balloons
     */
    int findMinArrowShots(std::vector<std::vector<int>>& points) {
        std::sort(points.begin(), points.end(), [](auto& a, auto& b) { return a[1] < b[1]; });

        int arrows = 1;                              // at least one arrow is required
        int clusterEnd = points[0][1];

        for (auto& p : points) {
            if (clusterEnd < p[0]) {                 // no overlap with the current cluster
                arrows++;
                clusterEnd = p[1];
            }
        }

        return arrows;
    }
};

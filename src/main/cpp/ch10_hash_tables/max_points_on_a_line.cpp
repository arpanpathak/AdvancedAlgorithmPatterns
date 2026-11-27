#include <vector>
#include <unordered_map>
#include <limits>

class MaxPointsOnALine {
public:
    /**
     * @param points point coordinates
     * @return       max points on a single line
     */
    int maxPoints(std::vector<std::vector<int>>& points) {
        if (points.size() <= 2) return (int)points.size();

        int best = 1;

        for (int i = 0; i < (int)points.size(); i++) {
            int same = 1;
            std::unordered_map<double, int> slopes;

            for (int j = i + 1; j < (int)points.size(); j++) {
                int dx = points[j][0] - points[i][0];
                int dy = points[j][1] - points[i][1];

                if (dx == 0 && dy == 0) { same++; best = std::max(best, same); continue; }

                double slope;
                if (dx == 0) slope = std::numeric_limits<double>::infinity();
                else if (dy == 0) slope = 0.0;
                else slope = (double)dy / dx;

                slopes[slope]++;
                best = std::max(best, slopes[slope] + same);
            }
        }

        return best;
    }
};

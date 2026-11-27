#include <set>
#include <utility>
#include <vector>

class CountRectangles {
public:
    /**
     * @param points list of (x, y)
     * @return       number of axis-aligned rectangles
     */
    int countRectangles(std::vector<std::vector<int>>& points) {
        std::set<std::pair<int, int>> set;

        for (auto& p : points) set.insert({p[0], p[1]});

        int count = 0;

        for (int i = 0; i < (int)points.size(); i++) {
            for (int j = i + 1; j < (int)points.size(); j++) {
                int x1 = points[i][0], y1 = points[i][1];
                int x2 = points[j][0], y2 = points[j][1];

                if (x1 == x2 || y1 == y2) continue;   // not a diagonal

                if (set.count({x1, y2}) && set.count({x2, y1})) {
                    count++;                           // the other two corners exist
                }
            }
        }

        return count / 2;                              // each rectangle counted twice
    }
};

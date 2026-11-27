#include <map>
#include <set>
#include <vector>

class TheSkylineProblem {
public:
    /**
     * @param buildings [left, right, height]
     * @return         skyline key points [[x, height], ...]
     */
    std::vector<std::vector<int>> getSkyline(std::vector<std::vector<int>>& buildings) {
        std::vector<std::pair<int, int>> points;

        for (auto& b : buildings) {
            points.push_back({b[0], -b[2]});                // start = negative
            points.push_back({b[1], b[2]});                 // end = positive
        }
        std::sort(points.begin(), points.end());

        std::multiset<int> heights = {0};                   // active heights (max at rbegin)
        std::vector<std::vector<int>> result;
        int prev = 0;

        for (auto [x, h] : points) {
            if (h < 0) heights.insert(-h);                  // start
            else heights.erase(heights.find(h));            // end: remove one occurrence

            int current = *heights.rbegin();
            if (current != prev) {
                result.push_back({x, current});
                prev = current;
            }
        }

        return result;
    }
};

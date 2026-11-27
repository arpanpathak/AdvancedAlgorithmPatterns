#include <vector>
#include <algorithm>

class IntervalListIntersections {
public:
    /**
     * @param firstList  first interval list
     * @param secondList second interval list
     * @return           all intersections
     */
    std::vector<std::vector<int>> intervalIntersection(std::vector<std::vector<int>>& firstList,
                                                       std::vector<std::vector<int>>& secondList) {
        std::vector<std::vector<int>> result;
        int i = 0, j = 0;

        while (i < (int)firstList.size() && j < (int)secondList.size()) {
            int lo = std::max(firstList[i][0], secondList[j][0]);
            int hi = std::min(firstList[i][1], secondList[j][1]);

            if (lo <= hi) result.push_back({lo, hi});

            if (firstList[i][1] < secondList[j][1]) i++;
            else j++;
        }

        return result;
    }
};

#include <vector>
#include <algorithm>

class InsertInterval {
public:
    /**
     * @param intervals   the sorted, non-overlapping intervals
     * @param newInterval the interval to insert
     * @return            the updated sorted, non-overlapping intervals
     */
    std::vector<std::vector<int>> insert(
        const std::vector<std::vector<int>>& intervals,
        const std::vector<int>& newInterval) {
        std::vector<std::vector<int>> result;
        int i = 0, n = (int)intervals.size();

        while (i < n && intervals[i][1] < newInterval[0]) {   // phase 1: before
            result.push_back(intervals[i]);
            i++;
        }

        std::vector<int> merged = newInterval;

        while (i < n && intervals[i][0] <= merged[1]) {       // phase 2: overlap
            merged[0] = std::min(merged[0], intervals[i][0]);
            merged[1] = std::max(merged[1], intervals[i][1]);
            i++;
        }
        result.push_back(merged);

        while (i < n) {                                       // phase 3: after
            result.push_back(intervals[i]);
            i++;
        }

        return result;
    }
};

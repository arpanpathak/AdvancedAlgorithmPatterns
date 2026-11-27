#include <vector>
#include <algorithm>

class MergeIntervals {
public:
    /**
     * @param intervals the intervals to merge, each [start, end] inclusive
     * @return          the merged non-overlapping intervals
     */
    std::vector<std::vector<int>> merge(std::vector<std::vector<int>>& intervals) {
        std::sort(intervals.begin(), intervals.end());   // sorts by start
        int index = 0;

        for (int i = 1; i < (int)intervals.size(); i++) {
            if (intervals[i][0] > intervals[index][1]) {
                intervals[++index] = intervals[i];       // flush + start new
            } else {
                intervals[index][1] = std::max(intervals[index][1], intervals[i][1]);
            }
        }
        intervals.resize(index + 1);
        return intervals;
    }
};

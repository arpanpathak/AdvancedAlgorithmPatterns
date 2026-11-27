#include <algorithm>
#include <vector>

class NonOverlappingIntervals {
public:
    /**
     * @param intervals [start, end] pairs
     * @return          minimum intervals to remove for a non-overlapping set
     */
    int eraseOverlapIntervals(std::vector<std::vector<int>>& intervals) {
        std::sort(intervals.begin(), intervals.end());            // sort by start

        int removed = 0;
        int prevEnd = intervals[0][1];

        for (int i = 1; i < (int)intervals.size(); i++) {
            if (intervals[i][0] < prevEnd) {              // overlap
                removed++;
                prevEnd = std::min(prevEnd, intervals[i][1]);     // keep the earlier-ending one
            } else {
                prevEnd = intervals[i][1];
            }
        }

        return removed;
    }
};

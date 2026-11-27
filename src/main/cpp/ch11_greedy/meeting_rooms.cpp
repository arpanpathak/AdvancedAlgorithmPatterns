#include <algorithm>
#include <vector>

class MeetingRooms {
public:
    /**
     * @param intervals intervals[i] = [start, end], half-open
     * @return          true iff no two intervals overlap
     */
    bool canAttendMeetings(std::vector<std::vector<int>>& intervals) {
        std::sort(intervals.begin(), intervals.end());           // sort by start

        for (int i = 0; i < (int)intervals.size() - 1; i++) {
            if (intervals[i + 1][0] < intervals[i][1]) {         // next starts before this ends
                return false;
            }
        }

        return true;
    }
};

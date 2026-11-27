#include <algorithm>
#include <functional>
#include <queue>
#include <vector>

class MeetingRoomsII {
public:
    /**
     * @param intervals intervals[i] = [start, end], half-open
     * @return          minimum number of rooms needed
     */
    int minMeetingRooms(std::vector<std::vector<int>>& intervals) {
        std::sort(intervals.begin(), intervals.end());

        std::priority_queue<int, std::vector<int>, std::greater<int>> heap;  // end times

        for (auto& m : intervals) {
            if (!heap.empty() && m[0] >= heap.top()) {
                heap.pop();                         // earliest-ending room is free: reuse
            }
            heap.push(m[1]);                        // this meeting occupies a room
        }

        return heap.size();                         // peak occupancy = rooms needed
    }
};

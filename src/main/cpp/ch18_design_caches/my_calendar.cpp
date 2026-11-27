#include <map>

class MyCalendar {
    std::map<int, int> cal;

public:
    /**
     * @param startTime interval start (inclusive)
     * @param endTime   interval end (exclusive)
     * @return          true iff booked without overlap
     */
    bool book(int startTime, int endTime) {
        auto it = cal.upper_bound(startTime);       // first start > ours

        if (it != cal.end() && it->first < endTime) return false;   // next overlaps
        if (it != cal.begin()) {
            auto prev = std::prev(it);              // last start <= ours
            if (startTime < prev->second) return false;             // prev overlaps
        }

        cal[startTime] = endTime;
        return true;
    }
};

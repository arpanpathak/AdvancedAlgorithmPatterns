#include <algorithm>
#include <functional>
#include <queue>
#include <vector>

class MeetingRoomsIII {
    struct Busy { long long endTime; int index; };
    struct BusyCmp { bool operator()(const Busy& a, const Busy& b) const {
        return a.endTime > b.endTime || (a.endTime == b.endTime && a.index > b.index);
    }};

public:
    /**
     * @param n        number of rooms (0..n-1)
     * @param meetings meetings[i] = [start, end]
     * @return         the room that hosted the most meetings (smallest index on ties)
     */
    int mostBooked(int n, std::vector<std::vector<int>>& meetings) {
        std::sort(meetings.begin(), meetings.end());

        std::vector<int> usage(n, 0);
        std::priority_queue<Busy, std::vector<Busy>, BusyCmp> busy;
        std::priority_queue<int, std::vector<int>, std::greater<int>> free;

        for (int i = 0; i < n; i++) free.push(i);

        for (auto& m : meetings) {
            long long start = m[0], duration = m[1] - m[0];

            while (!busy.empty() && busy.top().endTime <= start) {
                free.push(busy.top().index);                // release freed rooms
                busy.pop();
            }

            if (!free.empty()) {
                int room = free.top(); free.pop();          // lowest-numbered free room
                busy.push({start + duration, room});
                usage[room]++;
            } else {
                Busy earliest = busy.top(); busy.pop();     // delay into earliest-freed room
                busy.push({earliest.endTime + duration, earliest.index});
                usage[earliest.index]++;
            }
        }

        int max = -1, result = -1;

        for (int i = 0; i < n; i++) {
            if (usage[i] > max) { max = usage[i]; result = i; }
        }

        return result;
    }
};

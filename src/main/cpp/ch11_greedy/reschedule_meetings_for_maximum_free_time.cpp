#include <vector>
#include <algorithm>

class RescheduleMeetingsForMaximumFreeTime {
public:
    /**
     * @param eventTime day length
     * @param k         movable meetings
     * @param startTime meeting starts
     * @param endTime   meeting ends
     * @return          max contiguous free time
     */
    int maxFreeTime(int eventTime, int k, std::vector<int>& startTime, std::vector<int>& endTime) {
        int n = startTime.size();
        std::vector<int> gaps(n + 1);

        gaps[0] = startTime[0];

        for (int i = 1; i < n; i++) gaps[i] = startTime[i] - endTime[i - 1];
        gaps[n] = eventTime - endTime[n - 1];

        int window = 0;

        for (int i = 0; i <= k; i++) window += gaps[i];

        int best = window;

        for (int i = k + 1; i < (int)gaps.size(); i++) {
            window += gaps[i] - gaps[i - k - 1];
            best = std::max(best, window);
        }

        return best;
    }
};

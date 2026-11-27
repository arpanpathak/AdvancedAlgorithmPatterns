import java.util.*;

public class MeetingRooms {
    /**
     * @param intervals intervals[i] = [start, end], half-open
     * @return          true iff no two intervals overlap
     */
    public boolean canAttendMeetings(int[][] intervals) {
        Arrays.sort(intervals, Comparator.comparingInt(a -> a[0]));   // sort by start

        for (int i = 0; i < intervals.length - 1; i++) {
            if (intervals[i + 1][0] < intervals[i][1]) {   // next starts before this ends
                return false;
            }
        }

        return true;
    }
}

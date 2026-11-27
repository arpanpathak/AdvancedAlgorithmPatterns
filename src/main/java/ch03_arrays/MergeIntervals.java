import java.util.*;

public class MergeIntervals {
    /**
     * @param intervals the intervals to merge, each [start, end] inclusive
     * @return          the merged non-overlapping intervals
     */
    public int[][] merge(int[][] intervals) {
        Arrays.sort(intervals, (a, b) -> a[0] - b[0]);   // sort by start
        int index = 0;

        for (int i = 1; i < intervals.length; i++) {
            if (intervals[i][0] > intervals[index][1]) {
                intervals[++index] = intervals[i];       // flush + start new
            } else {
                intervals[index][1] = Math.max(intervals[index][1], intervals[i][1]);
            }
        }

        return Arrays.copyOf(intervals, index + 1);
    }
}

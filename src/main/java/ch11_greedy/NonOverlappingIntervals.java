import java.util.*;

public class NonOverlappingIntervals {
    /**
     * @param intervals [start, end] pairs
     * @return          minimum intervals to remove for a non-overlapping set
     */
    public int eraseOverlapIntervals(int[][] intervals) {
        Arrays.sort(intervals, Comparator.comparingInt(a -> a[0]));   // sort by start

        int removed = 0;
        int prevEnd = intervals[0][1];

        for (int i = 1; i < intervals.length; i++) {
            if (intervals[i][0] < prevEnd) {              // overlap
                removed++;
                prevEnd = Math.min(prevEnd, intervals[i][1]);   // keep the earlier-ending one
            } else {
                prevEnd = intervals[i][1];
            }
        }

        return removed;
    }
}

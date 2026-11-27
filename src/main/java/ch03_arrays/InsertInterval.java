import java.util.*;

public class InsertInterval {
    /**
     * @param intervals   the sorted, non-overlapping intervals
     * @param newInterval the interval to insert
     * @return            the updated sorted, non-overlapping intervals
     */
    public int[][] insert(int[][] intervals, int[] newInterval) {
        List<int[]> result = new ArrayList<>();
        int i = 0, n = intervals.length;

        while (i < n && intervals[i][1] < newInterval[0]) {   // phase 1: before
            result.add(intervals[i]);
            i++;
        }

        int[] merged = newInterval.clone();

        while (i < n && intervals[i][0] <= merged[1]) {       // phase 2: overlap
            merged[0] = Math.min(merged[0], intervals[i][0]);
            merged[1] = Math.max(merged[1], intervals[i][1]);
            i++;
        }
        result.add(merged);

        while (i < n) {                                       // phase 3: after
            result.add(intervals[i]);
            i++;
        }

        return result.toArray(new int[0][]);
    }
}

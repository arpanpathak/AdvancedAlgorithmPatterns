import java.util.*;

public class MeetingRoomsII {
    /**
     * @param intervals intervals[i] = [start, end], half-open
     * @return          minimum number of rooms needed
     */
    public int minMeetingRooms(int[][] intervals) {
        Arrays.sort(intervals, Comparator.comparingInt(a -> a[0]));

        PriorityQueue<Integer> heap = new PriorityQueue<>();   // end times of ongoing meetings

        for (int[] m : intervals) {
            if (!heap.isEmpty() && m[0] >= heap.peek()) {
                heap.poll();                        // earliest-ending room is free: reuse
            }
            heap.offer(m[1]);                       // this meeting occupies a room
        }

        return heap.size();                         // peak occupancy = rooms needed
    }
}

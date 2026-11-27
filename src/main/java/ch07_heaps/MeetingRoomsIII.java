import java.util.*;

public class MeetingRoomsIII {
    private record Busy(long endTime, int index) {}

    /**
     * @param n        number of rooms (0..n-1)
     * @param meetings meetings[i] = [start, end]
     * @return         the room that hosted the most meetings (smallest index on ties)
     */
    public int mostBooked(int n, int[][] meetings) {
        Arrays.sort(meetings, Comparator.comparingInt(m -> m[0]));

        int[] usage = new int[n];
        PriorityQueue<Busy> busy = new PriorityQueue<>(
            Comparator.comparingLong(Busy::endTime).thenComparingInt(Busy::index));
        PriorityQueue<Integer> free = new PriorityQueue<>();

        for (int i = 0; i < n; i++) free.offer(i);

        for (int[] m : meetings) {
            long start = m[0], duration = m[1] - m[0];

            while (!busy.isEmpty() && busy.peek().endTime() <= start) {
                free.offer(busy.poll().index());            // release freed rooms
            }

            if (!free.isEmpty()) {
                int room = free.poll();                     // lowest-numbered free room
                busy.offer(new Busy(start + duration, room));
                usage[room]++;
            } else {
                Busy earliest = busy.poll();                // delay into earliest-freed room
                busy.offer(new Busy(earliest.endTime() + duration, earliest.index()));
                usage[earliest.index()]++;
            }
        }

        int max = -1, result = -1;

        for (int i = 0; i < n; i++) {
            if (usage[i] > max) { max = usage[i]; result = i; }
        }

        return result;
    }
}

import java.util.*;

public class MyCalendar {
    private final TreeMap<Integer, Integer> cal = new TreeMap<>();

    /**
     * @param startTime interval start (inclusive)
     * @param endTime   interval end (exclusive)
     * @return          true iff booked without overlap
     */
    public boolean book(int startTime, int endTime) {
        Map.Entry<Integer, Integer> prev = cal.floorEntry(startTime);
        Map.Entry<Integer, Integer> next = cal.ceilingEntry(startTime);

        if (prev != null && startTime < prev.getValue()) return false;
        if (next != null && next.getKey() < endTime) return false;

        cal.put(startTime, endTime);
        return true;
    }
}

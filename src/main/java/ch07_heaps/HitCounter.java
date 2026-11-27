import java.util.*;

public class HitCounter {
    private final Deque<Integer> hits = new LinkedList<>();

    /**
     * @param timestamp record a hit at this time
     */
    public void hit(int timestamp) {
        hits.offer(timestamp);
    }

    /**
     * @param timestamp query time
     * @return         hits in the last 300 seconds
     */
    public int getHits(int timestamp) {
        while (!hits.isEmpty() && hits.peekFirst() <= timestamp - 300) {
            hits.pollFirst();
        }

        return hits.size();
    }
}

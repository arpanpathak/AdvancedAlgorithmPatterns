import java.util.*;

public class NumberOfRecentCalls {
    private final Deque<Integer> deque = new LinkedList<>();

    /**
     * @param t ping time (strictly increasing)
     * @return  pings in the last 3000 ms
     */
    public int ping(int t) {
        while (!deque.isEmpty() && deque.peekFirst() < t - 3000) deque.pollFirst();
        deque.offerLast(t);
        return deque.size();
    }
}

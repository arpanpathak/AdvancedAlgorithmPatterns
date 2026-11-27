import java.util.*;

public class MKAverage {
    private final int m, k;
    private final Deque<Integer> deque = new LinkedList<>();
    private final TreeMap<Integer, Integer> low = new TreeMap<>();    // k smallest
    private final TreeMap<Integer, Integer> high = new TreeMap<>();   // k largest
    private final TreeMap<Integer, Integer> mid = new TreeMap<>();    // the middle
    private int lowSize = 0, highSize = 0, midSize = 0;
    private long midSum = 0;

    public MKAverage(int m, int k) {
        this.m = m;
        this.k = k;
    }

    private void add(TreeMap<Integer, Integer> map, int v) {
        map.put(v, map.getOrDefault(v, 0) + 1);
    }

    private void remove(TreeMap<Integer, Integer> map, int v) {
        int c = map.get(v);
        if (c == 1) map.remove(v);
        else map.put(v, c - 1);
    }

    /**
     * @param num element to add
     */
    public void addElement(int num) {
        deque.add(num);

        // insert into the correct bucket
        if (lowSize < k || num <= low.lastKey()) {
            add(low, num); lowSize++;
            if (lowSize > k) { int x = low.lastKey(); remove(low, x); lowSize--; add(mid, x); midSize++; midSum += x; }
        } else if (highSize < k || num >= high.firstKey()) {
            add(high, num); highSize++;
            if (highSize > k) { int x = high.firstKey(); remove(high, x); highSize--; add(mid, x); midSize++; midSum += x; }
        } else {
            add(mid, num); midSize++; midSum += num;
        }

        // slide the window
        if (deque.size() > m) {
            int oldest = deque.poll();
            if (low.containsKey(oldest)) { remove(low, oldest); lowSize--; }
            else if (high.containsKey(oldest)) { remove(high, oldest); highSize--; }
            else { remove(mid, oldest); midSize--; midSum -= oldest; }
        }

        // rebalance buckets back to k / k / m-2k
        while (lowSize < k && !mid.isEmpty()) {
            int x = mid.firstKey(); remove(mid, x); midSize--; midSum -= x;
            add(low, x); lowSize++;
        }

        while (highSize < k && !mid.isEmpty()) {
            int x = mid.lastKey(); remove(mid, x); midSize--; midSum -= x;
            add(high, x); highSize++;
        }

        while (lowSize > k) {
            int x = low.lastKey(); remove(low, x); lowSize--;
            add(mid, x); midSize++; midSum += x;
        }

        while (highSize > k) {
            int x = high.firstKey(); remove(high, x); highSize--;
            add(mid, x); midSize++; midSum += x;
        }
    }

    /**
     * @return average of the middle m-2k elements
     */
    public int calculateMKAverage() {
        if (deque.size() < m) return -1;
        return (int) (midSum / (m - 2 * k));
    }
}

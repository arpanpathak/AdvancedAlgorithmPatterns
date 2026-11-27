import java.util.*;

public class SlidingWindowMedianLazy {
    private PriorityQueue<Double> minHeap = new PriorityQueue<>();   // larger half
    private PriorityQueue<Double> maxHeap = new PriorityQueue<>(Collections.reverseOrder());
    private TreeMap<Double, Integer> dead = new TreeMap<>();         // lazy-deletion counter

    private void balance() {
        if (maxHeap.size() > minHeap.size() + 1) minHeap.offer(maxHeap.poll());
        if (minHeap.size() > maxHeap.size()) maxHeap.offer(minHeap.poll());
    }

    private void prune() {
        while (!maxHeap.isEmpty() && dead.getOrDefault(maxHeap.peek(), 0) > 0) {
            double x = maxHeap.poll();
            int c = dead.get(x);
            if (c == 1) dead.remove(x); else dead.put(x, c - 1);
        }

        while (!minHeap.isEmpty() && dead.getOrDefault(minHeap.peek(), 0) > 0) {
            double x = minHeap.poll();
            int c = dead.get(x);
            if (c == 1) dead.remove(x); else dead.put(x, c - 1);
        }
    }

    /**
     * @param nums the input array
     * @param k    sliding window size
     * @return     the median of every window of size k
     */
    public double[] medianSlidingWindow(int[] nums, int k) {
        double[] result = new double[nums.length - k + 1];

        for (int i = 0; i < nums.length; i++) {
            if (maxHeap.isEmpty() || nums[i] <= maxHeap.peek()) maxHeap.offer((double) nums[i]);
            else minHeap.offer((double) nums[i]);
            balance();

            if (i >= k) dead.merge((double) nums[i - k], 1, Integer::sum);  // mark dead

            prune();
            balance();                                        // pruning shifts sizes!

            if (i >= k - 1) {
                result[i - k + 1] = maxHeap.size() == minHeap.size()
                    ? (maxHeap.peek() + minHeap.peek()) / 2.0
                    : maxHeap.peek();
            }
        }

        return result;
    }
}

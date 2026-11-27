import java.util.*;

public class MedianFinder {
    private PriorityQueue<Integer> minHeap = new PriorityQueue<>();          // larger half
    private PriorityQueue<Integer> maxHeap =                                 // smaller half
        new PriorityQueue<>(Collections.reverseOrder());

    /**
     * @param num integer to add to the stream
     */
    public void addNum(int num) {
        minHeap.offer(num);                 // stage into the upper half
        maxHeap.offer(minHeap.poll());      // move its smallest into the lower half

        if (minHeap.size() < maxHeap.size()) {   // rebalance
            minHeap.offer(maxHeap.poll());
        }
    }

    /**
     * @return the median of all numbers seen so far
     */
    public double findMedian() {
        if (minHeap.size() > maxHeap.size()) {
            return minHeap.peek();               // odd count
        }

        return (minHeap.peek() + maxHeap.peek()) / 2.0;   // even count
    }
}

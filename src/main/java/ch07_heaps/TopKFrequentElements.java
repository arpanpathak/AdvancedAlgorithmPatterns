import java.util.*;

public class TopKFrequentElements {
    /**
     * @param nums input array
     * @param k    how many top-frequency elements to return
     * @return     the k most frequent elements
     */
    public int[] topKFrequent(int[] nums, int k) {
        Map<Integer, Integer> freq = new HashMap<>();

        for (int num : nums) freq.merge(num, 1, Integer::sum);   // Phase 1: count

        PriorityQueue<Integer> minHeap = new PriorityQueue<>(
            (a, b) -> freq.get(a) - freq.get(b));                 // ordered by frequency

        for (int num : freq.keySet()) {                           // Phase 2: keep top k
            minHeap.offer(num);
            if (minHeap.size() > k) minHeap.poll();               // evict the least frequent
        }

        int[] result = new int[minHeap.size()];
        int i = 0;

        for (int num : minHeap) result[i++] = num;
        return result;
    }
}

import java.util.*;

public class FindKClosestElementsHeap {
    /**
     * @param arr the array (sorted or not) to search in
     * @param k   the number of closest elements to return
     * @param x   the target value to be close to
     * @return    the k closest elements, in sorted order
     */
    public List<Integer> findClosestElements(int[] arr, int k, int x) {
        PriorityQueue<Integer> pq = new PriorityQueue<>((a, b) -> {
            int da = Math.abs(a - x), db = Math.abs(b - x);
            return da == db ? b - a : db - da;   // max-heap on (distance, value)
        });

        for (int element : arr) {
            pq.offer(element);
            if (pq.size() > k) pq.poll();
        }
        List<Integer> result = new ArrayList<>(pq);
        Collections.sort(result);
        return result;
    }
}

import java.util.*;

public class TopKFrequentElements {
    /**
     * @param nums input array
     * @param k    how many top-frequency elements to return
     * @return     the k most frequent elements (any order)
     */
    public int[] topKFrequent(int[] nums, int k) {
        Map<Integer, Integer> freq = new HashMap<>();

        for (int x : nums) freq.merge(x, 1, Integer::sum);          // count frequencies

        int[] unique = new int[freq.size()];
        int idx = 0;

        for (int key : freq.keySet()) unique[idx++] = key;

        int start = 0, end = unique.length - 1;

        while (start < end) {
            int pivotIndex = partition(unique, start, end, freq);
            if (pivotIndex < k - 1) start = pivotIndex + 1;
            else if (pivotIndex > k - 1) end = pivotIndex - 1;
            else break;
        }

        return Arrays.copyOf(unique, k);                            // the k most frequent
    }

    private int partition(int[] nums, int start, int end, Map<Integer, Integer> freq) {
        int pivotIdx = start + new Random().nextInt(end - start + 1);
        swap(nums, pivotIdx, end);                                  // random pivot to the end
        int pivot = freq.get(nums[end]);

        int i = start;

        for (int j = start; j < end; j++) {
            if (freq.get(nums[j]) >= pivot) swap(nums, i++, j);     // high frequency first
        }
        swap(nums, i, end);
        return i;
    }

    private void swap(int[] a, int i, int j) {
        int t = a[i]; a[i] = a[j]; a[j] = t;
    }
}

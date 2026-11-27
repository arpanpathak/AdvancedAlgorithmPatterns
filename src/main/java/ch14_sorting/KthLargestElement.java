import java.util.Random;

public class KthLargestElement {
    private final Random random = new Random();

    /**
     * @param nums input array
     * @param k    1-indexed rank (largest)
     * @return     the k-th largest element
     */
    public int findKthLargest(int[] nums, int k) {
        int left = 0, right = nums.length - 1;
        int target = nums.length - k;                // index of the k-th largest

        while (left <= right) {
            int pivotIndex = partition(nums, left, right);
            if (pivotIndex == target) return nums[pivotIndex];
            if (pivotIndex < target) left = pivotIndex + 1;
            else right = pivotIndex - 1;
        }

        return -1;
    }

    private int partition(int[] nums, int left, int right) {
        int pivotIdx = left + random.nextInt(right - left + 1);
        swap(nums, pivotIdx, right);                 // random pivot to the end
        int pivot = nums[right];

        int i = left;

        for (int j = left; j < right; j++) {
            if (nums[j] <= pivot) swap(nums, i++, j);
        }
        swap(nums, i, right);                        // pivot to its final spot
        return i;
    }

    private void swap(int[] a, int i, int j) {
        int t = a[i]; a[i] = a[j]; a[j] = t;
    }
}

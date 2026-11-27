public class NextPermutation {
    /**
     * @param nums array to advance to its next permutation (in place)
     */
    public void nextPermutation(int[] nums) {
        int pivot = -1;

        for (int i = nums.length - 2; i >= 0; i--) {         // find the rightmost ascent
            if (nums[i] < nums[i + 1]) { pivot = i; break; }
        }

        if (pivot < 0) {                                     // maximal: wrap
            reverse(nums, 0);
            return;
        }

        int swapIdx = nums.length - 1;

        while (nums[swapIdx] <= nums[pivot]) swapIdx--;      // smallest larger element
        swap(nums, pivot, swapIdx);

        reverse(nums, pivot + 1);                            // suffix descending -> ascending
    }

    private void reverse(int[] nums, int start) {
        int l = start, r = nums.length - 1;

        while (l < r) swap(nums, l++, r--);
    }

    private void swap(int[] nums, int i, int j) {
        int t = nums[i]; nums[i] = nums[j]; nums[j] = t;
    }
}

public class SortColors {
    /**
     * @param nums array of 0s, 1s, 2s (sorted in place, one pass)
     */
    public void sortColors(int[] nums) {
        int low = 0, high = nums.length - 1, i = 0;

        while (i <= high) {
            if (nums[i] == 0) {
                swap(nums, i++, low++);       // move the 0 into the left region
            } else if (nums[i] == 1) {
                i++;                          // already home
            } else {
                swap(nums, i, high--);        // move the 2 right; i stays
            }
        }
    }

    private void swap(int[] a, int i, int j) {
        int t = a[i]; a[i] = a[j]; a[j] = t;
    }
}

public class RotateArray {
    /**
     * @param nums array to rotate (in place)
     * @param k    steps to rotate right
     */
    public void rotate(int[] nums, int k) {
        int n = nums.length;
        k %= n;                              // effective shift

        reverse(nums, 0, n - 1);
        reverse(nums, 0, k - 1);
        reverse(nums, k, n - 1);
    }

    private void reverse(int[] a, int l, int r) {
        while (l < r) {
            int t = a[l]; a[l] = a[r]; a[r] = t;
            l++; r--;
        }
    }
}

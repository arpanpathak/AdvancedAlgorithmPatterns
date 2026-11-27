public class FirstMissingPositive {
    /**
     * @param nums input array
     * @return     smallest positive integer missing from nums
     */
    public int firstMissingPositive(int[] nums) {
        int n = nums.length;

        for (int i = 0; i < n; i++)                        // sanitize non-positives
            if (nums[i] <= 0) nums[i] = n + 1;

        for (int i = 0; i < n; i++) {                      // mark presence via the sign
            int v = Math.abs(nums[i]);
            if (v >= 1 && v <= n && nums[v - 1] > 0) {
                nums[v - 1] = -nums[v - 1];
            }
        }

        for (int i = 0; i < n; i++)                        // first unmarked cell
            if (nums[i] > 0) return i + 1;
        return n + 1;
    }
}

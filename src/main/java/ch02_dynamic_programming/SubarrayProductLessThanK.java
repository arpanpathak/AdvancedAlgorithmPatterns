public class SubarrayProductLessThanK {
    /**
     * @param nums input array
     * @param k    bound (exclusive)
     * @return     count of subarrays with product < k
     */
    public int numSubarrayProductLessThanK(int[] nums, int k) {
        if (k <= 1) return 0;

        int count = 0, product = 1, left = 0;

        for (int right = 0; right < nums.length; right++) {
            product *= nums[right];

            while (product >= k) product /= nums[left++];

            count += right - left + 1;
        }

        return count;
    }
}

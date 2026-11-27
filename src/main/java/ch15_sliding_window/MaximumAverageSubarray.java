public class MaximumAverageSubarray {
    /**
     * @param nums input array
     * @param k    window size
     * @return     maximum average of any length-k subarray
     */
    public double findMaxAverage(int[] nums, int k) {
        double windowSum = 0;
        double maxAverage = Double.NEGATIVE_INFINITY;   // not 0: negative windows must count

        for (int i = 0; i < nums.length; i++) {
            windowSum += nums[i];                       // the entering element

            if (i >= k - 1) {                           // window is full
                maxAverage = Math.max(maxAverage, windowSum / k);
                windowSum -= nums[i - k + 1];           // the leaving element
            }
        }

        return maxAverage;
    }
}

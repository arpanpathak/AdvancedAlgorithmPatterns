public class SplitArrayLargestSum {
    /**
     * @param nums input array
     * @param k    number of subarrays
     * @return     minimized largest subarray sum
     */
    public int splitArray(int[] nums, int k) {
        long lo = 0, hi = 0;

        for (int num : nums) { lo = Math.max(lo, num); hi += num; }

        while (lo < hi) {
            long mid = lo + (hi - lo) / 2;

            int parts = 1;
            long running = 0;

            for (int num : nums) {
                if (running + num > mid) { parts++; running = 0; }
                running += num;
            }

            if (parts <= k) hi = mid;
            else lo = mid + 1;
        }

        return (int) lo;
    }
}

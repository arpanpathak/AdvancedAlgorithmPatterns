public class MaximumValueOfAnOrderedTripletII {
    /**
     * @param nums input array
     * @return     max (nums[i] - nums[j]) * nums[k]
     */
    public long maximumTripletValue(int[] nums) {
        long best = 0, maxValue = 0, maxDiff = 0;

        for (int k : nums) {
            best = Math.max(best, maxDiff * k);

            maxDiff = Math.max(maxDiff, maxValue - k);
            maxValue = Math.max(maxValue, k);
        }

        return best;
    }
}

public class NumberOfZeroFilledSubarrays {
    /**
     * @param nums input array
     * @return     count of zero-only subarrays
     */
    public long zeroFilledSubarray(int[] nums) {
        long count = 0;
        int run = 0;

        for (int num : nums) {
            if (num == 0) {
                run++;
                count += run;
            } else {
                run = 0;
            }
        }

        return count;
    }
}

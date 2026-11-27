public class SetMismatch {
    /**
     * @param nums array with one duplicate
     * @return     [duplicate, missing]
     */
    public int[] findErrorNums(int[] nums) {
        int n = nums.length;
        boolean[] seen = new boolean[n + 1];
        int duplicate = 0;
        long actual = 0;

        for (int num : nums) {
            if (seen[num]) duplicate = num;
            seen[num] = true;
            actual += num;
        }

        long expected = (long) n * (n + 1) / 2;
        int missing = (int) (expected - (actual - duplicate));
        return new int[]{duplicate, missing};
    }
}

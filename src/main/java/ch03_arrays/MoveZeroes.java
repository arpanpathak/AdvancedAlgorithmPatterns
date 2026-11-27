public class MoveZeroes {
    /**
     * @param nums the array to modify in place
     *             (mutated so all zeros are moved to the end)
     */
    public void moveZeroes(int[] nums) {
        int write = 0;

        for (int read = 0; read < nums.length; read++) {
            if (nums[read] != 0) {
                nums[write++] = nums[read];       // compact kept elements
            }
        }

        while (write < nums.length) {
            nums[write++] = 0;                    // zero-fill the tail
        }
    }
}

public class RemoveElement {
    /**
     * @param nums array (mutated)
     * @param val  value to remove
     * @return     new length
     */
    public int removeElement(int[] nums, int val) {
        int i = 0;

        for (int j = 0; j < nums.length; j++) {
            if (nums[j] != val) nums[i++] = nums[j];
        }

        return i;
    }
}

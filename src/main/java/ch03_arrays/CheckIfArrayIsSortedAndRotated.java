public class CheckIfArrayIsSortedAndRotated {
    /**
     * @param nums input array
     * @return     true iff sorted and rotated
     */
    public boolean check(int[] nums) {
        int count = 0;
        int n = nums.length;

        for (int i = 0; i < n; i++) {
            if (nums[i] > nums[(i + 1) % n]) count++;
        }

        return count <= 1;
    }
}
